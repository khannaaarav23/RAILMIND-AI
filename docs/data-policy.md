# Data and safety policy

## Allowed inputs

- Synthetic schedules, stations, track segments, train events, inspection images, and labels created for this project.
- Public datasets or images whose terms permit the planned use and redistribution (when redistribution is intended).

For public inputs, keep a small provenance record with the source URL, publisher, license/terms, retrieval date, and any transformation. Follow the dataset's attribution and redistribution rules.

## Prohibited inputs

Do not add or use:

- Confidential CRIS code, documents, screenshots, datasets, credentials, or internal system details.
- Personal or sensitive information.
- Data copied from internship systems or materials, even if it seems anonymized.
- Credentials, tokens, private keys, or database passwords in source control.

This project is independent of CRIS systems. Use no CRIS network, API, account, VPN, or internal environment.

## Local handling

- **.env** and local model weights are ignored by Git.
- Keep large raw inputs and generated outputs outside the repository unless there is a clear license and reproducibility reason to include a small sample.
- Prefer deterministic synthetic fixtures committed with the project.
- Before publishing, inspect the staged files and Git history for accidental secrets or restricted data.

## Safe interpretation

The simulation is simplified and does not encode real-world signalling, dispatch rules, or validated safety constraints. Computer-vision output is an experimental observation only. The copilot is read-only and limited to controlled simulated data. No output should be presented as an operational recommendation.
