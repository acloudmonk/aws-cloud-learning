# aws-cloud-learning

Learn AWS from the ground up through short lessons, hands-on labs, and a serverless capstone.

## Start here

1. Follow the [beginner roadmap](docs/roadmap.md). Start with Week 1 to set up account access and billing alerts.
2. Use the [AWS documentation and YouTube resources](docs/resources.md) alongside each week.
3. Use the [lab guide](labs/README.md) to document each exercise and verify cleanup.
4. Read the [contribution guide](CONTRIBUTING.md) before committing or opening a pull request.

## Repository structure

```text
aws-cloud-learning/
├── README.md
├── CONTRIBUTING.md
├── .gitignore
├── .github/
│   └── pull_request_template.md
├── docs/
│   ├── roadmap.md
│   └── resources.md
└── labs/
    └── README.md
```

Add each exercise under `labs/<number>-<topic>/` when work begins. Keep its instructions, sample data, code, and any infrastructure template together. The capstone will follow the same layout.

Install the AWS CLI v2 for the CLI exercises. The capstone introduces Python and the AWS SAM CLI, with tool versions recorded in the lab once it is built.
