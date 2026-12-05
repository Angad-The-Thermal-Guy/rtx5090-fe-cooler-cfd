# Publishing this repo (GitHub Desktop)

1. Open **GitHub Desktop** > File > **Add local repository** > choose this folder (`rtx5090-fe-cooler-cfd`). When it says "this directory does not appear to be a Git repository", click **create a repository** here instead. Name: `rtx5090-fe-cooler-cfd`.
2. Click **Publish repository**. Untick "Keep this code private" so recruiters can see it.
3. Replace the placeholder `YOUR-GITHUB-USERNAME` with your username in `README.md` and `docs/linkedin_post.md`, then commit and push.
4. **Interactive 3D viewer:** on github.com, open the repo > Settings > Pages > Source: *Deploy from a branch*, Branch: `main`, folder `/ (root)`. After a minute the viewer is at `https://YOUR-GITHUB-USERNAME.github.io/rtx5090-fe-cooler-cfd/site/`.
5. **Pin it:** your GitHub profile > Customize your pins > tick this repo.
6. **About box** (gear icon next to "About" on the repo page): description *"CFD-ready model of a 575 W GPU cooler: quarter symmetry, sweep meshing, hand-calc predictions, Ansys Fluent plan"*; topics `cfd`, `ansys-fluent`, `heat-transfer`, `thermal-management`, `meshing`, `cadquery`, `pyfluent`.

File sizes are all under GitHub's 100 MB limit (largest: the prepared SolidCraft file, ~11 MB, and the STEP exports, ~10 MB each).

When the Fluent results are in: fill in `results/results.yaml`, run `python results/build_results.py`, save the figures into `results/`, change the "Fluent runs" badge in the README from *planned* to *done*, and commit.
