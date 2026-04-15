    MEETING SUMMARY TEMPLATE
             (Plain ASCII, With Example Content)

MEETING INFORMATION

Meeting Title: System Integration Sync
Date: 2026-01-28
Time and Duration: 10:00 - 11:15 (75 minutes)
Organizer: John Smith
Meeting Link:
Recording Link:
Transcript Link:
Teams Channel Link:

ATTENDEES

Format for each attendee, Add any information per attendee from exchange, outlook or teams:
Full Name - Role
Attendance Mode: In Person / Online
Spoke: Yes / No
Example attendees:
John Smith - System Architect
Attendance: Online
Spoke: Yes
Sarah Cohen - Verification Lead
Attendance: Online
Spoke: Yes
Michael Levy - Integration Engineer
Attendance: In Person
Spoke: No
Dana Shahar - PMO
Attendance: Online
Spoke: Yes

EXECUTIVE SUMMARY

This meeting focused on reviewing the current system integration status,
highlighting blockers in the verification flow, and aligning on the next
cycle timeline. Key decisions were made regarding log formats, regression
execution ownership, and integration handoff sequencing. The main risks
identified relate to tool instability and unclear ownership of two open
defects. Team alignment is good and the project remains on track with
adjusted timelines.

DETAILED DISCUSSION BY TOPIC

4.1 Topic: Integration Status
Background:
Status review of subsystem integration, including new H2B flow components.
Discussion Summary:

John reviewed the updated integration matrix.
Sarah flagged several inconsistencies between sim environment
and replay logs.
Dana emphasized the need for daily status updates for PMO tracking.

Decisions:

Integration matrix will be updated daily at 17:00.
All new logs must use the unified naming format agreed last week.

Risks / Issues:

Missing coverage for two new test scenarios.
Risk of delayed regression due to unstable runner.

References:

Integration matrix document:

4.2 Topic: Verification Blockers
Background:
Multiple regressions failed due to simulator timeouts.
Discussion Summary:

Sarah presented the failure statistics.
John explained that the root cause is still under investigation.
Michael suggested testing older versions of the replay engine.

Decisions:

A dedicated debug session will be scheduled for tomorrow.
Team will test with previous replay version to isolate issues.

Risks:

Potential schedule slip if replay instability continues.

4.3 Topic: Handoff Process
Background:
Clarification requested for ownership during nightly regression shifts.
Discussion Summary:

Dana asked to define clear responsibility boundaries.
John suggested introducing an "handoff checklist".
Team agreed checklist must include test list, environment status,
open defects, and owner notes.

Decisions:

Draft checklist by end of week.
Ownership during nightly runs assigned to integration team.

ACTION ITEMS

Format:
Action:
Proposed By:
Assigned To:
Due Date:
Priority:
Notes:
Example items:
Action: Test regression using previous replay version
Proposed By: Sarah Cohen
Assigned To: Michael Levy
Due Date: 2026-01-29
Priority: High
Notes: Use archived runner from January build.
Action: Create handoff checklist draft
Proposed By: Dana Shahar
Assigned To: John Smith
Due Date: 2026-01-31
Priority: Medium
Notes: Include environment validity line.
Action: Update integration matrix daily
Proposed By: John Smith
Assigned To: All subsystem owners
Due Date: Daily at 17:00
Priority: High

IN-MEETING CHAT LOG

6.1 Chat Summary:
Chat focused on log formatting rules and sharing the failing seed list.
6.2 Full Chat Log:
10:12 Sarah: "Uploading failing seeds now"
10:14 Michael: "Received, will review"
10:36 John: "Reminder to use new log name format"
10:47 Dana: "Please send daily updates by 17:00"
11:01 Sarah: "Replay issue seems version-dependent"

SUPPORTING LINKS

Recording:
Transcript:
Shared Folder:
Reference Logs:
Meeting Channel:

OPTIONAL ENHANCEMENTS (IF AI SUPPORTS THEM)

Speaker contribution summary
Automated risk detection
Timeline of discussion events
Suggested next steps
