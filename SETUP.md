# Install Harish Developer Studio

1. Create a **public** repository on GitHub named `harishsuresh121-dot` (exactly your login). If it already exists, open it. Initialize it with a README if necessary. Use the main branch.
2. Extract this ZIP. In the repository, choose **Add file → Upload files**. Drag the contents of the extracted Harish-Developer-Studio folder into the upload area, not the outer folder. Include the `.github`, `assets`, and `scripts` folders and the two Markdown files.
3. Commit the changes. Verify your repository root has `README.md`, `assets/studio.svg`, `scripts/render_studio.py`, and `.github/workflows/studio.yml`.
4. Open the repository's **Actions** tab, enable Actions if prompted, select **Refresh developer studio**, and click **Run workflow** on the main branch. The initial SVG already works before this step. The workflow uses GitHub's built-in token; no personal access token or external credentials needed.
5. If the workflow cannot push, check repository Settings → Actions → General → Workflow permissions, and allow read/write for this repository if permitted. Review the log before changing settings. 
6. Visit https://github.com/harishsuresh121-dot to see your profile.

## Notes
- Public data only. Initial snapshot is labelled preview; once the workflow succeeds the graphic displays its real refresh time in IST.
- Hourly scheduled jobs can be delayed by GitHub. GitHub may disable scheduled workflows after inactivity; manually rerun if needed. A failed API request leaves the previous graphic untouched.
- No artificial contribution counts, paid services, or personal tokens.
- To pause refreshes, disable the workflow in Actions. The last image remains.
- See https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme and https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule.

