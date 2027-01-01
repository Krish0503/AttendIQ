# AttendIQ interview guide

## A 30-second introduction

“I built AttendIQ to test two approaches to classroom attendance. A teacher can use a class photo or record a spoken roll call. The app compares faces or voices against enrolled students, shows a proposed list and waits for confirmation. I built the landing page in React and the application in Python with Streamlit and Supabase. My main reliability lesson was that a failed recording and an absent student are different outcomes.”

## Three-minute demo

Before the interview, open two browser profiles and test permissions on the actual device. Use an isolated demo database and consenting participants. For the voice demonstration, enroll a voice for everyone in the subject. Keep a clear, consented photo ready in case the microphone is noisy.

| Time | What to show | What to explain |
| --- | --- | --- |
| 0:00–0:25 | Open the landing page and click Start AI Attendance. | React is the presentation layer. The link opens a separate Python application. |
| 0:25–0:55 | In the teacher portal, create a subject and open Share code. | A subject belongs to one teacher. The QR code contains an invitation URL. |
| 0:55–1:25 | In the other browser, sign in with a face and confirm the invitation. | New students can enroll their voice. A student and subject pair can be enrolled only once. |
| 1:25–2:05 | Analyze a classroom photo. Review the list and discard it. | The model proposes matches. Only enrolled IDs count and multiple photos can support one mark. |
| 2:05–2:40 | Record one speaker at a time with pauses. Review and save once. | A voice score measures similarity. A bad recording should trigger a retry. |
| 2:40–3:00 | Show the teacher’s class history and refresh the student portal. | One session has one timestamp and one row per enrolled student. Discarding the earlier photo review wrote nothing. |

## Implementation questions

**What did you train yourself?**  
Dlib and Resemblyzer supply pretrained encoders. I fit a linear SVM to the stored face vectors and student IDs. I did not train a deep neural network from scratch. With one registered identity, I skip the SVM and check distance directly.

**How do you handle a stranger?**  
The face classifier can propose a known ID for an unfamiliar face. I compare the candidate’s stored vector with the observed vector using Euclidean distance. I reject distances above 0.6. Classroom attendance filters IDs against the chosen subject. Face sign-in can still be fooled by a photo because this project has no liveness challenge.

**How does the voice path work?**  
I decode mono audio at 16 kHz, split it at pauses, remove non-speech and reject segments with less than half a second of usable samples. Resemblyzer returns a 256-dimensional unit vector. Its dot product with a stored unit vector gives cosine similarity. I take the best candidate at or above 0.65, retaining the strongest match per student. This is speaker matching, not speech transcription. Simultaneous voices may merge into one segment.

**Are the thresholds accuracy scores?**  
No. They are starting decision thresholds. Measuring accuracy requires consented, separate enrollment and test samples from multiple people, devices, rooms and lighting conditions. I would measure false accepts, false rejects and incorrect classroom marks. Synthetic fixtures demonstrate control flow only.

**Why did you block voice attendance for incomplete profiles?**  
The current review can save only present or absent. A student without a voice profile cannot be matched. Using the photo path avoids assigning an absence for missing enrollment data.

**What did you fix during testing?**  
An empty speech segment could still produce an embedding. A decode failure also returned an empty result that the UI treated as all students absent. I reject unusable inputs, separate recording errors from valid results, and require at least one enrolled match. A partial match still needs teacher review.

**How does the schema prevent duplicates?**  
Teachers own subjects. Students and subjects form a many-to-many relationship through `subject_students`. A separate `attendance_logs` table keeps historical marks after unenrollment. The session timestamp stays stable across retries. The application checks for an already committed session, and a composite primary key provides a second check. Starting a completely new analysis creates a different session.

**Why these technologies?**  
React gives the public page responsive navigation and a walkthrough. Streamlit keeps the camera, audio widgets, model calls and teacher review in Python. Supabase provides relational storage and joined queries. The trade-offs are model startup cost, Streamlit reruns, and a classifier cache local to each Python process.

**What would you avoid claiming?**  
Avoid claims about real-world accuracy, attendance time saved, identity assurance or production scale without measurements. Mention the remaining limits openly, including biometric privacy, no liveness detection, dependence on clear audio, and manual review of the proposed list.

## Résumé wording

- Built a classroom attendance demo using React, Python, Streamlit and Supabase with subject invitations, teacher review and student attendance history.
- Integrated dlib face embeddings, a linear SVM and Resemblyzer speaker matching, with regression tests for invalid recordings, unmatched photos, roster changes and save retries.
