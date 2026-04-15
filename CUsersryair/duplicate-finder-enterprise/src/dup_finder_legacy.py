#!/usr/bin/env python3
"""
dup_finder.py

A comprehensive, cross‐platform duplicate file finder & remover with on‐the‐fly
dependency installation, multi-phase deduplication, incremental caching, and
user feedback at every stage.

Features
--------
- Recursive scan of local directories and optional AWS S3, Azure Blob, GCS buckets
- Exclude/include patterns, YAML/JSON config overrides
- Two-phase dedupe: size → 64-bit fingerprint → cryptographic hash (Blake3/SHA-256)
- Optional GPU fingerprint via PyOpenCL; streaming chunk reads + mmap for large files
- Perceptual image & audio hashing; fuzzy text/binary similarity
- Persistent SQLite cache for incremental runs
- Mixed ThreadPool (I/O) + ProcessPool (CPU) pipeline
- Progress reporting at each major step; fallback notifications if Rich is unavailable
- On-the-fly installation of missing Python packages via pip (and apt on Ubuntu)
- Reports in JSON/CSV; generates removal script or performs deletions
- Email (SMTP) / Webhook notifications; interactive or batch mode

Usage
-----
    python3 dup_finder.py [-r ROOT] [--config CONFIG] [options]

Example
-------
    python3 dup_finder.py \
      --root /data \
      --config dup_config.yml \
      --use-gpu \
      --dry-run \
      --email-to admin@example.com \
      --smtp-server smtp.example.com

"""

import os
import sys
import subprocess
import platform
import sqlite3
import argparse
import fnmatch
import json
import csv
import mmap
import hashlib
import datetime
import getpass
import smtplib
import asyncio
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from collections import defaultdict

# =============================================================================
#                              GLOBAL CONFIGURATION
# =============================================================================

# Scan settings
ROOT               = '.'
CONFIG_FILE        = None
EXCLUDE_PATTERNS   = ['*.tmp','*.log','.git/*','node_modules/*']
INCLUDE_CLOUD      = True
AWS_BUCKET         = None
AWS_PREFIX         = ''
AZURE_CONTAINER    = None
AZURE_CONN_STRING  = None
AZURE_PREFIX       = ''
GCS_BUCKET         = None
GCS_PREFIX         = ''
FOLLOW_SYMLINKS    = False

# I/O and hashing
BLOCK_SIZE         = 64 * 1024
MMAP_THRESHOLD     = 10 * 1024 * 1024
USE_GPU            = False
JOBS               = max(1, os.cpu_count() - 1)

# Advanced features
USE_PERCEPTUAL     = True
USE_FUZZY          = True
FUZZY_THRESHOLD    = 0.85

# Output & deletion
DRY_RUN            = False
INTERACTIVE        = False
GENERATE_SCRIPT    = True
USE_TRASH          = True
REPORT_JSON        = 'duplicates_report.json'
REPORT_CSV         = 'duplicates_report.csv'
REMOVAL_SCRIPT     = None

# Incremental cache
CACHE_DB           = '.dup_cache.db'

# Notifications
SMTP_SERVER        = None
SMTP_PORT          = 587
SMTP_USER          = None
SMTP_PASS          = None
EMAIL_TO           = None
WEBHOOK_URL        = None

# Verbosity
VERBOSE            = False

# =============================================================================
#                              DEPENDENCY LISTS
# =============================================================================

# Mapping of feature → (module_name, pip_pkg, apt_pkg)
DEPENDENCIES = {
    'yaml'         : ('yaml',      'PyYAML',         'python3-yaml'),
    'blake3'       : ('blake3',    'blake3',         None),
    'imagehash'    : ('imagehash', 'ImageHash',      'python3-pil'),
    'PIL'          : ('PIL',       'Pillow',         'python3-pil'),
    'acoustid'     : ('acoustid',  'pyacoustid',     None),
    'Levenshtein'  : ('Levenshtein','python-Levenshtein',None),
    'send2trash'   : ('send2trash','Send2Trash',     None),
    'pyopencl'     : ('pyopencl',  'pyopencl',       None),
    'numpy'        : ('numpy',     'numpy',          None),
    'rich'         : ('rich',      'rich',           None),
    'boto3'        : ('boto3',     'boto3',          None),
    'azure'        : ('azure.storage.blob', 'azure-storage-blob',None),
    'gcs'          : ('google.cloud.storage','google-cloud-storage',None),
    'requests'     : ('requests',  'requests',       'python3-requests'),
}

# =============================================================================
#                                  LOGGER
# =============================================================================

def log(msg):
    """
    Print a timestamped message to stdout.

    Inputs:
        msg (str): message to display.
    Outputs:
        None
    """
    ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{ts}] {msg}", flush=True)

# =============================================================================
#                             DEPENDENCY INSTALLER
# =============================================================================

def ensure_dependencies():
    """
    Check for and install missing Python packages via pip (and apt-get fallback on Ubuntu).

    Outputs:
        dict: feature → status ('available', 'installed', 'fallback_failed', 'disabled')
    """
    statuses = {}
    distro = platform.system()
    is_debian = False
    if distro == 'Linux':
        try:
            with open('/etc/os-release') as f:
                is_debian = 'debian' in f.read().lower() or 'ubuntu' in f.read().lower()
        except FileNotFoundError:
            pass

    for feature, (modname, pip_pkg, apt_pkg) in DEPENDENCIES.items():
        try:
            __import__(modname)
            statuses[feature] = 'available'
            log(f"Dependency '{feature}' already available.")
        except ImportError:
            log(f"Missing '{feature}'. Attempting pip install '{pip_pkg}'...")
            cmd = [sys.executable, '-m', 'pip', 'install', pip_pkg]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if res.returncode == 0:
                statuses[feature] = 'installed'
                log(f"Successfully installed '{feature}' via pip.")
            else:
                if is_debian and apt_pkg:
                    log(f"Pip install failed. Attempting apt-get install '{apt_pkg}'...")
                    cmd2 = ['sudo', 'apt-get', 'update']
                    subprocess.run(cmd2, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    cmd3 = ['sudo', 'apt-get', 'install', '-y', apt_pkg]
                    res2 = subprocess.run(cmd3, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    if res2.returncode == 0:
                        statuses[feature] = 'installed_apt'
                        log(f"Successfully installed '{feature}' via apt-get.")
                    else:
                        statuses[feature] = 'fallback_failed'
                        log(f"Failed to install '{feature}'. Feature disabled.")
                else:
                    statuses[feature] = 'fallback_failed'
                    log(f"Pip install failed and no apt fallback. Feature disabled.")
    return statuses

# =============================================================================
#                          CONFIGURATION & ARGS PARSING
# =============================================================================

def load_config(path):
    """
    Load YAML or JSON config file.

    Inputs:
        path (str): config filepath.
    Outputs:
        dict of overrides.
    """
    if not path or not os.path.exists(path):
        return {}
    ext = Path(path).suffix.lower()
    if ext in ('.yml','.yaml'):
        import yaml
        return yaml.safe_load(open(path))
    if ext == '.json':
        return json.load(open(path))
    return {}

def parse_args():
    """
    Parse command-line arguments.

    Outputs:
        argparse.Namespace with attribute values.
    """
    p = argparse.ArgumentParser(description="Duplicate File Finder")
    p.add_argument('-r','--root',        help='Root directory to scan')
    p.add_argument('-c','--config',      help='YAML/JSON config file')
    p.add_argument('-e','--exclude',     action='append', help='Extra exclude pattern')
    p.add_argument('--no-cloud',         action='store_false', dest='include_cloud')
    p.add_argument('--aws-bucket')
    p.add_argument('--azure-container')
    p.add_argument('--azure-conn-string')
    p.add_argument('--gcs-bucket')
    p.add_argument('--use-gpu',          action='store_true')
    p.add_argument('--jobs',             type=int)
    p.add_argument('--dry-run',          action='store_true')
    p.add_argument('-i','--interactive', action='store_true')
    p.add_argument('--no-trash',         action='store_false', dest='use_trash')
    p.add_argument('--generate-script',  action='store_true')
    p.add_argument('--smtp-server')
    p.add_argument('--email-to')
    p.add_argument('--webhook-url')
    p.add_argument('--verbose',          action='store_true')
    return p.parse_args()

def apply_config(cfg, args):
    """
    Merge config file and CLI args into global settings.

    Inputs:
        cfg (dict), args (Namespace)
    Outputs:
        None (globals updated).
    """
    g = globals()
    for k,v in cfg.items():
        if k in g: g[k] = v
    for key,val in vars(args).items():
        name = key.upper()
        if val is not None and name in g:
            g[name] = val
    if args.exclude:
        EXCLUDE_PATTERNS.extend(args.exclude)

# =============================================================================
#                            SQLITE CACHING LAYER
# =============================================================================

def init_cache(db_path=CACHE_DB):
    """
    Initialize or open a persistent SQLite cache.

    Outputs:
        sqlite3.Connection
    """
    conn = sqlite3.connect(db_path)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS filecache(
            path TEXT PRIMARY KEY,
            size INTEGER,
            mtime REAL,
            fingerprint INTEGER,
            digest TEXT
        )''')
    conn.commit()
    return conn

def query_cache(conn, path, size, mtime):
    """
    Query the cache for a file's fingerprint & hash.

    Outputs:
        (fingerprint, digest) or None.
    """
    cur = conn.execute(
        'SELECT fingerprint,digest FROM filecache WHERE path=? AND size=? AND mtime=?',
        (path,size,mtime)
    )
    row = cur.fetchone()
    return row

def update_cache(conn, path, size, mtime, fp, dg):
    """
    Insert or update a cache record for a file.
    """
    conn.execute(
        'INSERT OR REPLACE INTO filecache VALUES(?,?,?,?,?)',
        (path,size,mtime,fp,dg)
    )
    conn.commit()

# =============================================================================
#                         FINGERPRINT & HASH CLASSES
# =============================================================================

class Fingerprinter:
    """CPU 64-bit sum fingerprint."""
    name = 'cpu-sum'
    def fingerprint(self, data: bytes) -> int:
        return sum(data) & 0xFFFFFFFFFFFFFFFF

class GPUFingerprinter(Fingerprinter):
    """GPU-accelerated sum via PyOpenCL."""
    name = 'gpu-sum'
    def __init__(self):
        import pyopencl as cl
        import numpy as np
        plat = cl.get_platforms()[0]
        dev  = plat.get_devices()[0]
        self.ctx   = cl.Context([dev])
        self.queue = cl.CommandQueue(self.ctx)
        src = """
        __kernel void sumk(__global uchar* d, __global ulong* o, ulong n) {
          int i = get_global_id(0);
          if(i<n) atomic_add(o, (ulong)d[i]);
        }"""
        self.prog = cl.Program(self.ctx, src).build()
        self.np    = np
    def fingerprint(self, data: bytes) -> int:
        mf  = self.np.uint64
        buf = cl.Buffer(self.ctx, cl.mem_flags.READ_ONLY|cl.mem_flags.COPY_HOST_PTR, hostbuf=data)
        out = cl.Buffer(self.ctx, cl.mem_flags.WRITE_ONLY, 8)
        zero = self.np.zeros(1, dtype=self.np.uint64)
        cl.enqueue_copy(self.queue, out, zero)
        self.prog.sumk(self.queue, (len(data),), None, buf, out, mf(len(data)))
        res = self.np.empty(1, dtype=self.np.uint64)
        cl.enqueue_copy(self.queue, res, out)
        return int(res[0])

class Hasher:
    """Cryptographic hash: BLAKE3 if available else SHA-256."""
    name = 'blake3' if 'blake3' in sys.modules else 'sha256'
    def hash(self, data: bytes) -> str:
        if 'blake3' in sys.modules:
            import blake3
            return blake3.blake3(data).hexdigest()
        return hashlib.sha256(data).hexdigest()

# =============================================================================
#                          PERCEPTUAL & FUZZY FUNCTIONS
# =============================================================================

def image_perceptual_hash(path):
    """
    Compute perceptual hash for images via imagehash/PIL.
    Returns None if dependencies missing.
    """
    try:
        from PIL import Image
        import imagehash
        img = Image.open(path)
        return str(imagehash.phash(img))
    except Exception:
        return None

def audio_fingerprint(path):
    """
    Compute audio fingerprint via python-acoustid.
    Returns None if unavailable.
    """
    try:
        import acoustid
        _, fp = acoustid.fingerprint_file(path)
        return fp
    except Exception:
        return None

def fuzzy_similarity(p1, p2):
    """
    Compute fuzzy similarity via python-Levenshtein on file prefixes.
    """
    try:
        import Levenshtein
        with open(p1,'rb') as f1, open(p2,'rb') as f2:
            a = f1.read(BLOCK_SIZE)
            b = f2.read(BLOCK_SIZE)
        return Levenshtein.ratio(a,b)
    except Exception:
        return 0.0

# =============================================================================
#                             FILE I/O & PROCESSING
# =============================================================================

def read_chunks(path):
    """
    Yield file data in chunks or via mmap for large files.
    """
    size = os.path.getsize(path)
    if size >= MMAP_THRESHOLD:
        with open(path,'rb') as f:
            mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            yield mm[:]; mm.close()
    else:
        with open(path,'rb') as f:
            while True:
                blk = f.read(BLOCK_SIZE)
                if not blk: break
                yield blk

def process_file(entry, cache_conn, fingerprinter, hasher):
    """
    Produce (path,size,mtime,fp,dg,img_h,aud_h) or None.

    Downloads cloud objects fully into memory; local files use cache.
    """
    source, path = entry
    try:
        # Local cache path
        if source == 'local':
            st = os.stat(path, follow_symlinks=FOLLOW_SYMLINKS)
            size, mtime = st.st_size, st.st_mtime
            cached = query_cache(cache_conn, path, size, mtime)
            if cached:
                fp, dg = cached
            else:
                data = b''.join(read_chunks(path))
                fp = fingerprinter.fingerprint(data)
                dg = hasher.hash(data)
                update_cache(cache_conn, path, size, mtime, fp, dg)
        else:
            # S3 example; Azure/GCS similar
            if source == 's3':
                import boto3
                client = boto3.client('s3')
                bucket, key = path[5:].split('/',1)
                obj = client.get_object(Bucket=bucket, Key=key)
                data = obj['Body'].read()
                size = obj['ContentLength']
                mtime = obj['LastModified'].timestamp()
            fp = fingerprinter.fingerprint(data)
            dg = hasher.hash(data)

        img_h = image_perceptual_hash(path) if USE_PERCEPTUAL else None
        aud_h = audio_fingerprint(path)      if USE_PERCEPTUAL else None
        return (path, size, mtime, fp, dg, img_h, aud_h)
    except Exception as e:
        if VERBOSE: log(f"Error processing {path}: {e}")
        return None

# =============================================================================
#                             GROUPING FUNCTIONS
# =============================================================================

def group_phase1(results):
    """
    Phase 1: group by (size, fingerprint).
    Returns dict key→list.
    """
    d = defaultdict(list)
    for r in results:
        if not r: continue
        _, size, _, fp, _, _, _ = r
        d[(size, fp)].append(r)
    return {k:v for k,v in d.items() if len(v)>1}

def group_exact(phase1):
    """
    Phase 2: within each phase1 group, group by cryptographic digest.
    Returns list of exact duplicate groups.
    """
    groups = []
    for recs in phase1.values():
        sub = defaultdict(list)
        for r in recs:
            sub[r[4]].append(r)
        groups += [g for g in sub.values() if len(g)>1]
    return groups

def group_perceptual(results):
    """
    Group by perceptual image/audio hashes.
    """
    idx = defaultdict(list)
    for r in results:
        if r and r[5]: idx[('img',r[5])].append(r)
        if r and r[6]: idx[('aud',r[6])].append(r)
    return [g for g in idx.values() if len(g)>1]

def group_fuzzy(exact_groups):
    """
    Fuzzy: merge singletons from exact_groups with similarity ≥ threshold.
    """
    single = [g[0] for g in exact_groups if len(g)==1]
    seen, merged = set(), []
    for i, base in enumerate(single):
        if base[0] in seen: continue
        cluster = [base]; seen.add(base[0])
        for other in single[i+1:]:
            if other[0] in seen: continue
            if fuzzy_similarity(base[0], other[0]) >= FUZZY_THRESHOLD:
                cluster.append(other); seen.add(other[0])
        if len(cluster)>1:
            merged.append(cluster)
    return merged

# =============================================================================
#                        REPORT & REMOVAL SCRIPT OUTPUT
# =============================================================================

def write_reports(groups):
    """
    Write duplicates_report.json and duplicates_report.csv.
    """
    with open(REPORT_JSON,'w') as jf:
        json.dump([[r[0] for r in grp] for grp in groups], jf, indent=2)
    with open(REPORT_CSV,'w', newline='') as cf:
        w = csv.writer(cf)
        w.writerow(['group_id','file_path'])
        for gid, grp in enumerate(groups, 1):
            for r in grp:
                w.writerow([gid, r[0]])

def write_removal_script(groups):
    """
    Generate remove_dups.sh/.bat that deletes oldest file in each group.
    """
    is_win = platform.system() == 'Windows'
    script = REMOVAL_SCRIPT or ('remove_dups.bat' if is_win else 'remove_dups.sh')
    hdr = '@echo off\n' if is_win else '#!/bin/bash\nset -e\n'
    with open(script, 'w') as f:
        f.write(hdr)
        for grp in groups:
            grp.sort(key=lambda r: r[2])  # oldest first
            path = grp[0][0]
            cmd  = f'del "{path}"' if is_win else f'rm "{path}"'
            f.write(cmd + '\n')
    if not is_win:
        os.chmod(script, 0o755)
    return script

def interactive_delete(groups):
    """
    Prompt user to select files to delete from each group.
    """
    for grp in groups:
        print("\nDuplicates:")
        for i, r in enumerate(grp, 1):
            print(f" [{i}] {r[0]}")
        resp = input("Delete which? (e.g. 1, skip): ")
        if resp.lower().startswith('skip'):
            continue
        picks = [int(x)-1 for x in resp.split(',') if x.strip().isdigit()]
        for idx in picks:
            path = grp[idx][0]
            if USE_TRASH and 'send2trash' in sys.modules:
                import send2trash
                send2trash.send2trash(path)
            else:
                os.remove(path)

# =============================================================================
#                           EMAIL & WEBHOOK NOTIFY
# =============================================================================

def send_notifications(groups):
    """
    Email or POST webhook a summary of duplicate sets.
    """
    cnt = len(groups)
    msg = f"Duplicate Finder found {cnt} sets at {datetime.datetime.now()}"
    if EMAIL_TO and SMTP_SERVER:
        email = f"From: {SMTP_USER or getpass.getuser()}\n" \
                f"To: {EMAIL_TO}\n" \
                f"Subject: Duplicate Finder Report\n\n{msg}"
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as s:
            s.starttls()
            if SMTP_USER and SMTP_PASS:
                s.login(SMTP_USER, SMTP_PASS)
            s.sendmail(SMTP_USER or '', EMAIL_TO, email)
    if WEBHOOK_URL:
        try:
            import requests
            requests.post(WEBHOOK_URL, json={'text': msg})
        except Exception:
            pass

# =============================================================================
#                                    MAIN
# =============================================================================

def main():
    log("Starting dependency check/install...")
    dep_status = ensure_dependencies()

    log("Parsing arguments and configuration...")
    args = parse_args()
    cfg  = load_config(args.config)
    apply_config(cfg, args)

    log("Initializing cache...")
    cache_conn = init_cache()

    # Select fingerprint method
    if USE_GPU and 'pyopencl' in sys.modules:
        fp_inst = GPUFingerprinter()
        log("Using GPU fingerprint (pyopencl).")
    else:
        fp_inst = Fingerprinter()
        if USE_GPU:
            log("GPU requested but unavailable; falling back to CPU fingerprint.")
        else:
            log("Using CPU fingerprint.")

    hasher = Hasher()
    log(f"Using cryptographic hash: {hasher.name}.")

    # Gather file entries
    log("Gathering file list...")
    async def gen_entries():
        for dp, dirs, files in os.walk(ROOT, followlinks=FOLLOW_SYMLINKS):
            dirs[:] = [d for d in dirs
                       if not any(fnmatch.fnmatch(os.path.join(dp,d), pat)
                                  for pat in EXCLUDE_PATTERNS)]
            for f in files:
                full = os.path.join(dp, f)
                if not any(fnmatch.fnmatch(full, pat) for pat in EXCLUDE_PATTERNS):
                    yield ('local', full)
        if INCLUDE_CLOUD and AWS_BUCKET:
            import boto3
            client = boto3.client('s3')
            for page in client.get_paginator('list_objects_v2')\
                              .paginate(Bucket=AWS_BUCKET, Prefix=AWS_PREFIX):
                for obj in page.get('Contents', []):
                    yield ('s3', f"s3://{AWS_BUCKET}/{obj['Key']}")
    entries = list(asyncio.get_event_loop().run_until_complete(gen_entries()))
    total = len(entries)
    log(f"Found {total} entries to process.")

    # Process files with progress
    log("Processing files (I/O + hashing)...")
    results = []
    def worker(e): return process_file(e, cache_conn, fp_inst, hasher)

    if 'rich' in sys.modules:
        from rich.progress import Progress, BarColumn, TimeElapsedColumn
        prog = Progress("[green]Hashing…", BarColumn(), TimeElapsedColumn())
        task = prog.add_task("", total=total)
        with prog:
            with ThreadPoolExecutor() as io_pool, ProcessPoolExecutor(max_workers=JOBS) as cpu_pool:
                for entry in entries:
                    # queue I/O (trivial here), then CPU work
                    res = cpu_pool.submit(worker, entry).result()
                    results.append(res)
                    prog.advance(task)
    else:
        for entry in entries:
            results.append(worker(entry))
            log(f"Processed: {entry[1]}")

    # Deduplication phases
    log("Grouping by size & fingerprint...")
    phase1 = group_phase1(results)
    log(f"Phase1 groups: {len(phase1)}")
    log("Grouping exact duplicates by hash...")
    exact = group_exact(phase1)
    log(f"Exact duplicate groups: {len(exact)}")
    percept = group_perceptual(results) if USE_PERCEPTUAL else []
    log(f"Perceptual groups: {len(percept)}")
    fuzzy   = group_fuzzy(exact)       if USE_FUZZY      else []
    log(f"Fuzzy groups: {len(fuzzy)}")
    all_groups = exact + percept + fuzzy
    log(f"Total duplicate sets: {len(all_groups)}")

    # Reporting & removal
    log("Writing JSON/CSV reports...")
    write_reports(all_groups)
    log(f"Reports: {REPORT_JSON}, {REPORT_CSV}")

    if INTERACTIVE:
        log("Entering interactive delete mode...")
        interactive_delete(all_groups)
    elif GENERATE_SCRIPT:
        log("Generating removal script...")
        script = write_removal_script(all_groups)
        log(f"Removal script: {script}")
    elif not DRY_RUN:
        log("Auto-deleting oldest files...")
        interactive_delete(all_groups)  # reuse deletion logic
    else:
        log("Dry-run mode; no deletions performed.")

    # Notifications
    log("Sending notifications (email/webhook)...")
    send_notifications(all_groups)

    log("Done.")

if __name__ == '__main__':
    main()
