# Profile scripts

Everything on the profile page that is drawn, not written, comes from these scripts. They use only the Python standard library, except `render_activity.py`, which needs Pillow.

| Script | Draws | Runs |
| --- | --- | --- |
| `update_profile.py` | The repository and pull request tables between the `public-work` markers in `README.md` | Weekly, by `profile.yml` |
| `render_activity.py` | `assets/public-activity.gif` and `.png` | Weekly, by `profile.yml` |
| `render_languages.py` | `assets/languages.svg` | Weekly, by `profile.yml` |
| `render_typing.py` | `assets/typing.svg` and `assets/typing-static.svg` | By hand, after editing `LINES` |
| `render_cards.py` | `assets/cards/*.svg` | By hand, after editing `PROJECTS` |

`profile_theme.py` holds the shared colors and frame so every asset matches the banner.

The contribution snake is not drawn here. `.github/workflows/snake.yml` draws it daily and publishes it to the `output` branch.

## Running by hand

```bash
python3 scripts/render_typing.py
python3 scripts/render_cards.py
GITHUB_TOKEN=$(gh auth token) python3 scripts/render_languages.py
```

A card description longer than four lines stops `render_cards.py` with an error, so shorten the text rather than the check.
