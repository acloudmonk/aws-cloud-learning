# aws-cloud-learning

Learn AWS through hands-on labs that progress from account setup to building and operating a serverless workload.

## Start here

1. Follow the [beginner roadmap](docs/roadmap.md). Start with Week 1 to set up account access and billing alerts.
2. Continue with the [advanced roadmap](docs/advanced-roadmap.md) to add delivery, reliability, and operations skills. Follow the [expert roadmap](docs/expert-roadmap.md) for governance, audit, and recovery, then finish with the [Well-Architected review](labs/18-well-architected-review/README.md).
3. Use the [learning resources](docs/resources.md) and [lab guide](labs/README.md) as you work.
4. Read the [contribution guide](CONTRIBUTING.md) before committing or opening a pull request.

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
│   └── resources.md
└── labs/
    └── README.md
```

Add each exercise under `labs/<number>-<topic>/`. Keep its instructions, sample data, code, and infrastructure templates together.

Install AWS CLI v2 for cloud exercises. Labs 07–09 use Python 3.12 and the AWS SAM CLI.
