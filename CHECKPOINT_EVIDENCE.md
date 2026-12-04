# Group 10 technical checkpoint

The pilot verification is complete. The Brightspace report is pending. Claude's December 4 Brightspace review identified the requirement for one 2–4 page PDF named `Group10_TechnicalCheckpoint.pdf`, excluding screenshots and diagrams from the page count.

## Evidence

- [Reproducible verification notebook and observed output](Group10_Checkpoint_Verification_Snapshot.ipynb)
- [Source checks, Spark and S3 results, and cleanup record](Group10_Checkpoint_Source_Validation.md)
- [Editable architecture diagram](Group10_Checkpoint_Architecture.drawio)
- [Revised proposal for comparison](Group10_Final_Project_Proposal_Revised.md)

The 28-day pilot returned 80,472 rows and 153,178 units. The reshaped and joined Spark results had zero invalid units, missing calendar matches, and duplicate item–store–day keys. DuckDB wrote the local Parquet, Spark read it back, and the AWS CLI verified the S3 download by checksum. The temporary S3 resources were deleted.

## Team checklist before upload

- Draft and review the report in the team's own words. Include the title, Group 10, both names, and four sections covering project and dataset changes, architecture, progress by component, and challenges and remaining work by owner.
- Include the exported diagram and actual sample output. Use the notebook stdout and the recorded S3 CLI results as evidence. Label each result by how it was obtained.
- Record the data retrieval date if verified. Describe each member's actual contributions and verification steps. Complete the four-part AI Use Statement with the tools, purpose, relevant prompts, and how the team verified or modified the work.
- Confirm that the instructors can open this private branch link before including it in the report. Verify the upload instructions in Brightspace.
- Export the finished PDF to the course OneDrive folder.

This branch contains the checkpoint materials. The default `main` branch is reserved for the full project. No Brightspace submission has been made.
