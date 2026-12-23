# GitHub Night City

Your last 30 days of GitHub activity, drawn as a pixel-art skyline. Each building is one day. Look for the orange cat on the busiest rooftop.

[![Animated skyline and streaks for mantoku333](https://raw.githubusercontent.com/mantoku333/mantoku333/night-city/night-city.svg)](https://github.com/mantoku333)

The planet counts contributions since signup. The flame shows your current streak and the moon shows your longest one. The skyline, constellations and passing train are drawn in a single SVG using Python's standard library.

## Add it to your profile

Save this workflow as `.github/workflows/night-city.yml` in your profile repository. It writes the image to the default branch only when the output changes. Use a repository where Actions can push to that branch.

```yaml
name: Night City
on:
  workflow_dispatch:
  schedule:
    - cron: '17 3 * * *'

permissions:
  contents: write

jobs:
  draw:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: mantoku333/github-night-city@main
      - name: Save the skyline
        run: |
          git add -- assets/night-city.svg
          if git diff --cached --quiet; then exit 0; fi
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git commit -m "Refresh the skyline"
          git push
```

Run **Actions → Night City → Run workflow** once. After the first successful run, add this line to your README.

```markdown
![My contribution skyline](./assets/night-city.svg)
```

For a fixed version, replace `@main` with a reviewed commit SHA. [Mantoku's workflow](https://github.com/mantoku333/mantoku333/blob/main/.github/workflows/night-city.yml) keeps generated images on a separate branch.

## How it works

- The action reads GitHub's contribution calendar using the built-in workflow token. It defaults to the repository owner. Set the `username` input to display another user.
- The SVG includes daily counts visible to the supplied token. Only use data you intend to publish.
- The calendar ends on the current UTC date. A streak ending yesterday stays active until today ends. The earliest day wins ties for the cat.
- No JavaScript or external images are needed. The scene stays still when the viewer prefers reduced motion.

## Development

Run `python3 -m unittest` to test the renderer offline. To generate an SVG locally, set `PROFILE` and `GH_TOKEN` in your environment and run `python3 night_city.py`. The result is saved to `assets/night-city.svg`.
