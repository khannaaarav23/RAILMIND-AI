# Data and safety policy

## Allowed inputs

- Synthetic schedules, station/segment model parameters, train events, inspection images, and labels created for this project.
- A small, dated snapshot of public factual timetable fields with provenance in [data/README.md](../data/README.md). Do not present it as live status.
- Public datasets or images only when their terms permit the planned use and redistribution. Record the source URL, publisher, license/terms, retrieval date, and transformations.

## Prohibited inputs

Do not add or use:

- Confidential CRIS code, documents, screenshots, datasets, credentials, or internal system details.
- Personal or sensitive information.
- Data copied from internship systems or materials, even if it seems anonymized.
- Credentials, tokens, private keys, or database passwords in source control.

This project is independent of CRIS systems. Use no CRIS network, API, account, VPN, or internal environment.

## Local handling

- `.env` and local model weights are ignored by Git. Keep a random `AUTH_SECRET_KEY` in local `.env` only.
- Keep large raw inputs and generated outputs outside the repository unless there is a clear license and reproducibility reason to include a small sample.
- Before publishing, inspect staged files and Git history for accidental secrets or restricted data.

## Account roles

Passwords are stored as Argon2 hashes. Public signups are always viewers. Only an admin can change roles; the initial admin is created with the local bootstrap command. Viewers can inspect published schedule references and fixed demo runs. Admins can run custom, temporary what-if simulations and manage account roles; simulations do not edit the stored timetable. No role can control railway systems.

The account model has two roles only: viewer and admin. When the two-role migration is applied, any earlier editor account is changed to viewer; an administrator can promote it later if appropriate.

## Safe interpretation

Published timetable values are a static snapshot and may become outdated. The project does not connect to live train status. Simulation speed/capacity settings are illustrative and do not encode real-world signalling, dispatch rules, or validated safety constraints. Computer-vision output is synthetic research output only. The copilot is read-only and limited to approved project facts and simulated results. No output should be presented as an operational recommendation.
