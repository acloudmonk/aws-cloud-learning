# aws-cloud-learning

Learn AWS through hands-on labs that progress from account setup to building and operating a serverless workload.

## Start here

1. Use the [getting started guide](docs/start-here.md) to set up your own copy of the repository and open a practice pull request.
2. Follow the roadmaps in order. Start with [Beginner · Labs 01–08](docs/roadmap.md), continue with [Advanced · Labs 09–14](docs/advanced-roadmap.md), and finish with [Expert · Labs 15–18](docs/expert-roadmap.md).
3. Use the [lab index](labs/README.md) to see which exercises run locally, need AWS access, or can be done as tabletop exercises. The [learning resources](docs/resources.md) point to official guides and videos.

## Repository structure

```text
aws-cloud-learning/
├── README.md
├── CONTRIBUTING.md
├── .gitignore
├── .github/
│   ├── pull_request_template.md
│   └── workflows/
│       ├── capstone-checks.yml
│       └── sandbox-deploy.yml
├── docs/
│   ├── roadmap.md
│   ├── advanced-roadmap.md
│   ├── expert-roadmap.md
│   ├── resources.md
│   └── start-here.md
└── labs/
    └── README.md
```

Add each exercise under `labs/<number>-<topic>/`. Keep its instructions, sample data, code, and infrastructure templates together.
