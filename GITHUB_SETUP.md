# Publish the project on GitHub and GitHub Pages

These steps assume the project folder is named `pokemon-card-market` and you use Git in a terminal. The commit dates matter for the course: make the three commits on their real dates, using your own configured Git identity. Do not edit commit timestamps to simulate activity.

## 1. Create your GitHub account and public repository

1. Go to [github.com](https://github.com) and choose **Sign up**. Verify your email address and enable two-factor authentication if offered.
2. Choose a username you are comfortable showing publicly. Your Pages address will use it.
3. Choose **New repository**. Set the name to `pokemon-card-market`, choose **Public**, and leave **Add a README** unchecked because this project already contains one.
4. Copy the HTTPS repository address shown by GitHub. It will look like `https://github.com/YOUR-USERNAME/pokemon-card-market.git`.

## 2. Make the first commit today (Tuesday 1 December)

Before committing, set the name and email that you want attached to your commits. Use the same email as GitHub, or a GitHub-provided private `noreply` address.

```bash
cd /path/to/pokemon-card-market
git config --global user.name "Your Name"
git config --global user.email "YOUR-GITHUB-EMAIL"
git init -b main
git add README.md GITHUB_SETUP.md data/README.md analysis.py requirements.txt site .github .gitignore
git commit -m "Set up research question and reproducible project"
git remote add origin https://github.com/YOUR-USERNAME/pokemon-card-market.git
git push -u origin main
```

GitHub may ask you to authenticate in a browser. Use GitHub's sign-in flow or a personal access token; never paste credentials into the repository or a public chat.

## 3. Add data and analysis tomorrow (Wednesday 2 December)

Download the source CSV using the steps in `data/README.md`, run the Python analysis, inspect the figures and generated summary, then make the second dated commit:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python analysis.py
git add analysis.py figures results site/assets data/README.md
git commit -m "Add source data and initial time-series analyses"
git push
```

The raw CSV is ignored by Git by default. This is intentional until you check its size and redistribution terms. The repository must still contain clear download instructions so another person can reproduce the work.

## 4. Finalize and make the third commit Thursday (3 December)

Read `results/summary.md`; confirm the website describes the output you actually obtained, cite the source, and check that two PDFs are in `figures/`. Update your interpretation and project README, then commit:

```bash
git add README.md site figures results
git commit -m "Finalize findings and publish project site"
git push
```

Run `git log --date=short --pretty=format:"%h %ad %s"` and confirm there is at least one commit dated on each of 1, 2 and 3 December 2026. A later correction after the deadline can violate the course rules, so finish the final push before 23:59 on 3 December.

## 5. Turn on the website

This repository includes `.github/workflows/pages.yml`, which deploys the `site/` folder to GitHub Pages.

1. On GitHub, open the repository **Settings → Pages**.
2. Under **Build and deployment**, choose **GitHub Actions** as the source.
3. Open the **Actions** tab and wait for the Pages deployment workflow to finish successfully. The first run may take a few minutes.
4. The site address is `https://YOUR-USERNAME.github.io/pokemon-card-market/`. Open it in a private/incognito window to check that it is public.
5. Replace the placeholder URL in `README.md` with the actual address, commit and push that update on Thursday.

## 6. Submit

Before the deadline, send an email to `marthe.ballon@vub.be` with the subject `Project Advanced Math + YOUR NAME` and the public GitHub repository link. Include the Pages URL in the email body as a convenience. Check both links while signed out. Keep the final repository unchanged after the deadline.

## If you prefer GitHub Desktop

Install GitHub Desktop, sign in, choose **File → Add Local Repository**, select this folder, and publish it as a **Public** repository. Commit the initial files today, then make later commits on the two remaining dates. For Pages, select **Settings → Pages → GitHub Actions** as above. Make sure Desktop uses the same name/email configured on your GitHub account.
