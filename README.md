# Kays Lab skills

Claude skills for the Kays Lab (NC State University / NC Museum of Natural
Sciences), packaged as a Claude plugin marketplace. Each plugin is a group of
related skills; install only the groups you use.

## How the lab uses these skills

![How the Kays Lab uses Claude skills](docs/images/kays-lab-claude-setup.png)

## Plugins

![Kays Lab plugins and skills](docs/images/kays-lab-skills-map.png)

| Plugin | Skills | Audience |
|---|---|---|
| `research-workflow` | science-workflow-development | everyone writing analysis code |
| `camera-traps` | camera-trap-qc, camera-trap-activity-analysis, camtrap-interaction-analysis | lab |
| `computer-vision` | wildlife-cv-pipeline | lab |
| `movement` | gps-tracking-analysis, biologging-acc-imu, step-selection-functions | lab |
| `modeling` | hierarchical-ecological-models, integrated-data-stream-models | lab |
| `data-and-compute` | mdd-taxonomy, earth-engine, geocode-locations, hazel-hpc | lab |
| `figures-and-reports` | phylopic-silhouettes, science-data-dashboard | lab |
| `kays-writing` | kays-writing-style, kays-analysis-report-standards, kays-presentations | Roland, and anyone drafting text for him |
| `kays-personal` | wildlife-pop-env | Roland only (Claude Science) |
| `kays-projects` | camera-inat-stream-agreement, diel-activity-conventions | Roland only; each should move into its project's repo |

## Install

**Claude Code** (needs read access to this repo and stored git credentials:
`gh auth login`, then `gh auth setup-git`):

```
/plugin marketplace add Rolandisimo1/KaysLabSkills
/plugin install research-workflow@kays-lab-skills
/plugin install camera-traps@kays-lab-skills
```

Turn on auto-update for the marketplace in `/plugin` > Marketplaces, or run
`/plugin marketplace update kays-lab-skills` to pull changes.

**Claude app**: Customize > Skills > upload a single skill folder as a zip, or
Customize > Plugins > Add from a repository.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: work on a branch, open a pull
request, and Roland merges.

## Provenance

The tag `baseline-2026-10-11` holds every skill exactly as it was imported from
Roland's Claude account. `git diff baseline-2026-10-11` shows all changes since.
