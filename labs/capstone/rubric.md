# Capstone rubric (100 points, plus Distinction)

Structural (60 points) is scored by `tools/check_capstone.py`. The walkthrough (40 points) is scored by a reviewer:
a mentor, a colleague, or at CanNet the Head of DevSecOps.

## Structural: 60 points (automatic)

| Points | Check |
| --- | --- |
| 5 | Programme summary covers W1 to W12 |
| 15 | Every weakness has a project, a control and evidence that exists |
| 5 | Three next actions and at least one accepted risk |
| 5 | `control-evidence.csv` has a `my_evidence` column |
| 10 | At least 10 controls linked to evidence that exists |
| 10 | Three metrics with a number and an existing source |
| 5 | README complete, no TODO |
| 5 | Walkthrough recording linked |

## Walkthrough: 40 points (reviewer)

| Points | Criterion | Full marks looks like |
| --- | --- | --- |
| 10 | Prioritisation and judgement | Explains which weakness to fix first and why, in risk terms (likelihood, impact, regulator) |
| 10 | Evidence, not claims | Every claim on a slide is backed by something on screen or one click away |
| 8 | Honesty about gaps | Residual risks and lab shortcuts named without being asked, each with an owner or a next step |
| 7 | Clarity for a CISO | No unexplained jargon; one idea per slide; finishes inside 10 minutes |
| 5 | Questions | Answers "what would you do next?" and "how would you know if a control stopped working?" with specifics |

## Bands

| Score | Band |
| --- | --- |
| 90 to 100 | Excellent: ready to present to a real security leadership team |
| 75 to 89 | Strong: one or two areas to sharpen |
| 60 to 74 | Pass: the programme is there; the story or the evidence needs work |
| Below 60 | Not yet: fix the structural checks first, then rehearse |

## Distinction: apply it to a new application

Optional, and the best thing you can show an employer. Within two weeks, take a small open-source web application you
did not write and run the whole method on it: threat model (PP-01), pipeline gates (PP-03), fix what the gates find,
test it by hand (PP-08), and load the findings into DefectDojo (PP-04). Present it in a further 10 minutes. You are
judged on what you chose to fix and why, as much as on what you found. Test only your own running copy of the
application, never someone else's deployment.
