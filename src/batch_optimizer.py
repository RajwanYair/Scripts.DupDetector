"""
Batch Processing Optimizer
Intelligent batching and parallel processing

Features:
- Dynamic batch sizing
- Load balancing
- Parallel processing
- Priority queue
- Resource-aware scheduling

Author: Duplicate Detector Team
Version: 3.2.0
"""

import heapq
import logging
import multiprocessing
import queue
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class BatchTask:
    """Individual batch task."""

    task_id: str
    data: Any
    priority: int = 0

    def __lt__(self, other):
        """Compare by priority (higher priority first)."""
        return self.priority > other.priority


@dataclass
class BatchResult:
    """Batch processing result."""

    task_id: str
    result: Any
    duration: float
    success: bool
    error: Optional[str] = None


@dataclass
class BatchStats:
    """Batch processing statistics."""

    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    total_duration: float = 0.0
    avg_task_duration: float = 0.0
    throughput: float = 0.0  # tasks per second

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "success_rate": (
                f"{(self.completed_tasks / self.total_tasks * 100):.1f}%"
                if self.total_tasks > 0
                else "N/A"
            ),
            "total_duration": f"{self.total_duration:.2f}s",
            "avg_task_duration": f"{self.avg_task_duration * 1000:.1f}ms",
            "throughput": f"{self.throughput:.1f} tasks/s",
        }


class PriorityQueue:
    """Thread-safe priority queue."""

    def __init__(self):
        """Initialize priority queue."""
        self.heap = []
        self.lock = threading.Lock()

    def put(self, task: BatchTask):
        """Add task to queue."""
        with self.lock:
            heapq.heappush(self.heap, task)

    def get(self) -> Optional[BatchTask]:
        """Get highest priority task."""
        with self.lock:
            if self.heap:
                return heapq.heappop(self.heap)
            return None

    def size(self) -> int:
        """Get queue size."""
        with self.lock:
            return len(self.heap)

    def clear(self):
        """Clear queue."""
        with self.lock:
            self.heap.clear()


class DynamicBatchSizer:
    """Dynamically adjust batch size based on performance."""

    def __init__(
        self, initial_size: int = 100, min_size: int = 10, max_size: int = 1000
    ):
        """
        Initialize dynamic batch sizer.

        Args:
            initial_size: Starting batch size
            min_size: Minimum batch size
            max_size: Maximum batch size
        """
        self.current_size = initial_size
        self.min_size = min_size
        self.max_size = max_size

        self.recent_durations = []
        self.recent_throughputs = []
        self.max_history = 10

    def adjust(self, duration: float, task_count: int):
        """
        Adjust batch size based on performance.

        Args:
            duration: Batch processing duration
            task_count: Number of tasks in batch
        """
        throughput = task_count / duration if duration > 0 else 0

        self.recent_durations.append(duration)
        self.recent_throughputs.append(throughput)

        # Keep limited history
        if len(self.recent_durations) > self.max_history:
            self.recent_durations.pop(0)
            self.recent_throughputs.pop(0)

        # Need at least 2 data points
        if len(self.recent_throughputs) < 2:
            return

        # Check if throughput is improving
        recent_avg = sum(self.recent_throughputs[-3:]) / min(
            3, len(self.recent_throughputs)
        )
        overall_avg = sum(self.recent_throughputs) / len(self.recent_throughputs)

        if recent_avg > overall_avg * 1.1:
            # Improving - increase batch size
            self.current_size = min(self.max_size, int(self.current_size * 1.2))
        elif recent_avg < overall_avg * 0.9:
            # Degrading - decrease batch size
            self.current_size = max(self.min_size, int(self.current_size * 0.8))

    def get_size(self) -> int:
        """Get current batch size."""
        return self.current_size


class BatchProcessor:
    """Intelligent batch processor with dynamic optimization."""

    def __init__(
        self,
        num_workers: Optional[int] = None,
        use_processes: bool = False,
        logger: Optional[logging.Logger] = None,
    ):
        """
        Initialize batch processor.

        Args:
            num_workers: Number of worker threads/processes (default: CPU count)
            use_processes: Use processes instead of threads
            logger: Logger instance
        """
        self.num_workers = num_workers or multiprocessing.cpu_count()
        self.use_processes = use_processes
        self.logger = logger or logging.getLogger(__name__)

        self.priority_queue = PriorityQueue()
        self.batch_sizer = DynamicBatchSizer()
        self.stats = BatchStats()

        self.logger.info(
            f"Initialized batch processor: {self.num_workers} workers, "
            f"{'processes' if use_processes else 'threads'}"
        )

    def submit(self, task_id: str, data: Any, priority: int = 0):
        """
        Submit task for processing.

        Args:
            task_id: Unique task identifier
            data: Task data
            priority: Task priority (higher = more important)
        """
        task = BatchTask(task_id, data, priority)
        self.priority_queue.put(task)
        self.stats.total_tasks += 1

    def process_batch(
        self, processor_func: Callable[[Any], Any], timeout: Optional[float] = None
    ) -> List[BatchResult]:
        """
        Process all queued tasks in batches.

        Args:
            processor_func: Function to process each task's data
            timeout: Optional timeout per task in seconds

        Returns:
            List of batch results
        """
        results = []
        start_time = time.time()

        # Create executor
        if self.use_processes:
            executor_class = ProcessPoolExecutor
        else:
            executor_class = ThreadPoolExecutor

        with executor_class(max_workers=self.num_workers) as executor:
            while self.priority_queue.size() > 0:
                # Get batch
                batch_size = self.batch_sizer.get_size()
                batch = self._get_batch(batch_size)

                if not batch:
                    break

                # Process batch
                batch_start = time.time()
                batch_results = self._process_batch(
                    batch, processor_func, executor, timeout
                )
                batch_duration = time.time() - batch_start

                # Adjust batch size
                self.batch_sizer.adjust(batch_duration, len(batch))

                # Collect results
                results.extend(batch_results)

                # Update stats
                for result in batch_results:
                    if result.success:
                        self.stats.completed_tasks += 1
                    else:
                        self.stats.failed_tasks += 1

        # Final stats
        self.stats.total_duration = time.time() - start_time
        if self.stats.completed_tasks > 0:
            self.stats.avg_task_duration = (
                self.stats.total_duration / self.stats.completed_tasks
            )
            self.stats.throughput = (
                self.stats.completed_tasks / self.stats.total_duration
            )

        self.logger.info(
            f"Batch processing complete: {self.stats.completed_tasks} tasks "
            f"in {self.stats.total_duration:.1f}s"
        )

        return results

    def _get_batch(self, batch_size: int) -> List[BatchTask]:
        """Get next batch of tasks."""
        batch = []
        for _ in range(batch_size):
            task = self.priority_queue.get()
            if task is None:
                break
            batch.append(task)
        return batch

    def _process_batch(
        self,
        batch: List[BatchTask],
        processor_func: Callable[[Any], Any],
        executor: Any,
        timeout: Optional[float],
    ) -> List[BatchResult]:
        """Process a batch of tasks."""
        results = []

        # Submit all tasks
        future_to_task = {
            executor.submit(self._process_task, task, processor_func): task
            for task in batch
        }

        # Collect results
        for future in as_completed(future_to_task, timeout=timeout):
            task = future_to_task[future]
            try:
                result = future.result(timeout=1.0)
                results.append(result)
            except Exception as e:
                # Task failed
                results.append(
                    BatchResult(
                        task_id=task.task_id,
                        result=None,
                        duration=0.0,
                        success=False,
                        error=str(e),
                    )
                )

        return results

    def _process_task(
        self, task: BatchTask, processor_func: Callable[[Any], Any]
    ) -> BatchResult:
        """Process single task."""
        start_time = time.time()

        try:
            result = processor_func(task.data)
            duration = time.time() - start_time

            return BatchResult(
                task_id=task.task_id, result=result, duration=duration, success=True
            )
        except Exception as e:
            duration = time.time() - start_time

            return BatchResult(
                task_id=task.task_id,
                result=None,
                duration=duration,
                success=False,
                error=str(e),
            )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Batch Processing Optimizer Demo")
    print("=" * 60)

    # Example processor function
    def process_number(data):
        """Example: square a number."""
        time.sleep(0.01)  # Simulate work
        return data * data

    # Create processor
    processor = BatchProcessor(num_workers=4, use_processes=False)

    print("\n📝 Submitting tasks...")

    # Submit tasks with different priorities
    for i in range(100):
        priority = 10 if i < 10 else 5 if i < 50 else 1
        processor.submit(f"task_{i}", i, priority=priority)

    print(f"  Submitted {processor.stats.total_tasks} tasks")

    # Process
    print("\n⚙️  Processing batches...")
    results = processor.process_batch(process_number)

    print(f"\n✅ Completed {len(results)} tasks")

    # Show some results
    print("\n📊 Sample results:")
    for result in results[:5]:
        status = "✓" if result.success else "✗"
        print(
            f"  {status} {result.task_id}: {result.result} ({result.duration*1000:.1f}ms)"
        )

    # Stats
    print("\n📈 Processing Statistics:")
    stats = processor.stats.to_dict()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\n✨ Features:")
    print("  • Dynamic batch sizing")
    print("  • Priority-based scheduling")
    print("  • Load balancing")
    print("  • Process/thread pools")
    print("  • Performance monitoring")

    print("=" * 60)
