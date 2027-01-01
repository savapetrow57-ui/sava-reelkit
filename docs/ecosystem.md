# External tool catalog / Каталог 24 инструментов

The repository pages were checked on 2027-01-01. Licenses below are the upstream repository indications, not a component-by-component legal audit. No source was vendored, and no instructions/scripts were executed. ReelKit does not depend on these projects. Star counts were intentionally omitted.

## Development / Разработка

| Project | Use | Repository license | Priority |
| --- | --- | --- | --- |
| [Matt Pocock Skills](https://github.com/mattpocock/skills) | Engineering patterns, focused skills | MIT | first |
| [Superpowers](https://github.com/obra/superpowers) | Planning, test-first delivery, QA | MIT | first |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Reduce unnecessary complexity | MIT | optional |
| [GStack](https://github.com/garrytan/gstack) | Review, QA and release workflow | MIT | optional |
| [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) | Specification and product planning | MIT | optional |
| [GSD](https://github.com/open-gsd/gsd-core) | Spec-driven development | MIT | optional |

## Design / Дизайн

| Project | Use | Repository license | Priority |
| --- | --- | --- | --- |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Design system and UI choices | MIT | first |
| [Taste](https://github.com/Leonxlnx/taste-skill) | Art direction and UI references | MIT | optional |
| [Impeccable](https://github.com/pbakaus/impeccable) | Interface audit and polish | Apache-2.0 | first |
| [Archify](https://github.com/tt-a1i/archify) | Architecture and interactive diagrams | Apache-2.0 (historical MIT grants) | optional |
| [Understand Anything](https://github.com/KnowifyLab/Understand-Anything) | Codebase knowledge map | MIT | optional |
| [Diagram Design](https://github.com/cathrynlavery/diagram-design) | HTML/SVG diagram presentation | MIT | optional |

## Research / Исследования

| Project | Use | Repository license | Priority |
| --- | --- | --- | --- |
| [REA](https://github.com/morluto/rea) | Authorized reverse-engineering tasks only | MIT | separate |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Local code and document maps | Apache-2.0 / MIT (check component) | optional |
| [Agent Reach](https://github.com/Panniantong/Agent-Reach) | Public-source research when permitted | MIT | optional |
| [Career Ops](https://github.com/career-ops-hq/career-ops) | Job-search workflow; unrelated to video | MIT | separate |
| [Last 30 Days](https://github.com/mvanhorn/last30days-skill) | Recent public social research | MIT | first |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Context compression; careful accuracy review | Apache-2.0 | optional |

## Content / Контент

| Project | Use | Repository license | Priority |
| --- | --- | --- | --- |
| [Skills by Anthropic](https://github.com/anthropics/skills) | Document and presentation creation | Apache-2.0 for many skills; verify per folder | optional |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML-to-video rendering and compositing | Apache-2.0 | first |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Multi-stage video production and editing | AGPL-3.0 | first |
| [PPT Master](https://github.com/hugohe3/ppt-master) | Native PowerPoint generation | MIT; optional AGPL-3.0 dependency | optional |
| [Humanizer](https://github.com/blader/humanizer) | Natural editing of marketing copy | MIT | optional |
| [Marketing Skills](https://github.com/coreyhaines31/marketingskills) | Content experiments, analytics, SEO | MIT | first |

## Adoption plan

1. **Development:** select one primary method (Superpowers or focused Matt Pocock skills) rather than loading overlapping planning frameworks. Test against a clean copy of ReelKit.
2. **Design:** UI UX Pro Max / Impeccable when a visual editor exists. No need to install every style skill simultaneously.
3. **Research:** Last 30 Days / Agent Reach are optional research workflows; only authorized public sources. Avoid sending project media, private logs, or secrets. REA and Career Ops are separate purposes, not video pipeline dependencies.
4. **Content:** HyperFrames for independent animation/compositing and OpenMontage as a separate editor; ReelKit hands off ordinary local MP4, storyboard CSV and SRT, not a claimed native import format. OpenMontage is AGPL-3.0; do not copy it into MIT ReelKit without a license-specific review. Use independently under upstream terms. Marketing Skills helps publication experiments, not auto-posting.

Before each installation: inspect pinned commit and license, review instructions and dependencies, check platform permissions, quotas, telemetry and any costs. Test in isolation and record exact behavior. Never load all 24 as always-on instructions. This catalog is informational and does not execute external code or grant permissions.
