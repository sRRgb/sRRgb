"""Writes ../README.md. Edit the text here, then run: python readme.py"""
import pathlib


def pic(name, alt, mobile=True, attrs='width="100%"'):
    d = "(prefers-color-scheme: dark)"
    s = ""
    if mobile:
        s = (f'<source media="(max-width: 600px) and {d}" srcset="assets/{name}-m-dark.svg">'
             f'<source media="(max-width: 600px)" srcset="assets/{name}-m-light.svg">')
    return f'<picture>{s}<source media="{d}" srcset="assets/{name}-dark.svg"><img alt="{alt}" src="assets/{name}-light.svg" {attrs}></picture>'


def link(url, p):
    return f'<a href="{url}">{p}</a>'


def more(title, body):
    return f"<details>\n<summary><b>{title}</b></summary>\n\n{body}\n\n</details>\n"


md = f"""{pic("header", "Serhii Bilofastov. Engineering lead, hands-on backend. Kyiv, Ukraine")}

{link("https://u24.gov.ua/", pic("ukraine", "Stand with Ukraine. Russia's full-scale war against my country has been going on since 24 February 2022. Help Ukraine."))}

I've been building web products since 2016, mostly in **PHP**, with **Go** for some of the newer services. I currently work on a large e-commerce platform with its own marketplace, all of it one tightly integrated system. I'm on the marketing side: most of my projects plug straight into the platform, and at times I work on its core too. Besides writing backend code, I set up processes and work through the hard-to-find problems.

{pic("focus", "PHP backend: core platforms, APIs, admin panels, Laravel, MySQL, Redis, Elasticsearch, new services in PHP or Go, tests. Troubleshooting: production errors in Sentry and Kibana, slow spots under high load, failures between services and integrations, process and communication gaps. Leadership: mentoring, processes, sprint planning and backlog, code quality. Legacy and migrations: refactoring, monolith to microservices, data migration; REST and GraphQL contracts. Working with AI agents: Claude Code and Codex, project rules and decisions, hooks that stop a commit if checks fail, tests proven to catch real breakage.")}

## What I've worked on

{pic("career", "2022 to now: e-commerce platform and marketing. 2021 to 2022: logistics system built from scratch. 2019 to 2021: multi-language support and splitting a monolith. 2018 to 2019: leading a team, REST APIs. 2016 to 2018: full-stack web products.")}

## Problems I can help with

{more("Something breaks in production and nobody knows why", "I start from the evidence: error reports in Sentry, logs in Kibana, the data itself. Then I narrow it down to the cause and fix it there, so it doesn't come back in another form. I've done this on high-load systems and in large legacy codebases.")}
{more("The old codebase slows every change down", "Refactor in steps while the product keeps shipping: acceptance and integration tests first, static analysis to stop new mistakes, then pull out services where it makes sense. I've been through this with a large PHP monolith moving to microservices.")}
{more("Data has to move to a new system", "I've worked on data migration from legacy systems in logistics: consumers for the migration, contracts between the old and the new side, and tests around the whole path.")}
{more("The team is busy, but work moves slowly", "Often the problem is not in the code. I've led a team, set up processes and communication, taken part in scoping and sprint planning, and worked with product owners to put the backlog in order.")}
{more("A new service or admin panel is needed from scratch", "APIs, back-office tools and standalone services, from the first contract to production. Mostly PHP and Laravel, or another tool when it fits better.")}
{more("You want AI agents in the workflow, but not at the cost of quality", "An agent is as good as the rules and checks around it. In the [side project below](#side-project) agents get written rules and recorded decisions, a hook blocks any commit while the checks are red, and every new test has to be seen failing on deliberately broken code first.")}
## Stack

{pic("stack", "Main: PHP, Laravel, MySQL. PHP tools: Codeception, PHPStan, Twig. Data and queues: Redis, Elasticsearch, ClickHouse, PostgreSQL, RabbitMQ. APIs: REST, GraphQL, Google APIs. Diagnostics: Sentry, Kibana. Delivery: Docker, Jenkins, GitHub Actions, Git. AI agents: Claude Code, Codex, OpenAI. Also: Go, JavaScript.")}

## Side project

**[SW5e Master & Player App](https://github.com/Nikitaenterprise/sw5e-master-player-app)** (contributor). A companion app for in-person Star Wars 5e games: the game master runs it on a laptop, players open their character sheets on their phones, and nobody needs internet. Built largely with AI agents, under strict rules and automated checks.

## Contact

Write to me about PHP platforms, engineering management, or a problem that refuses to be found.

{link("mailto:sergey.belofastov@gmail.com", pic("btn-email", "Email", False, 'height="44"'))}
{link("https://www.linkedin.com/in/srgb/", pic("btn-linkedin", "LinkedIn", False, 'height="44"'))}
{link("https://t.me/srrgb", pic("btn-telegram", "Telegram", False, 'height="44"'))}
{link("https://x.com/srrrgb", pic("btn-x", "X / Twitter", False, 'height="44"'))}

Based in Kyiv. Away from work I'm usually snowboarding, skiing or gaming.

To support Ukraine: [United24](https://u24.gov.ua/), the official state fundraising platform, or [Come Back Alive](https://savelife.in.ua/en/), a foundation that helps the defenders.
"""
(pathlib.Path(__file__).parent.parent / "README.md").write_text(md)
