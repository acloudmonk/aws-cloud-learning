# Lab 02 · Store a file in a private S3 bucket

## Goal

Create an Amazon S3 bucket with Block Public Access enabled, upload and download a text file using your named AWS profile, and verify that the downloaded bytes match the original.

An S3 **bucket** is a container for objects. An **object** contains data and metadata. Its **key** identifies it within the bucket. In this lab the key is `lab-02/sample.txt`. The slash is part of the key and the S3 console displays the prefix like a folder.

## Prerequisites

- Complete the CLI verification in [Lab 01](../01-account-and-cli/README.md). Use the same learning account, named profile, and lab Region. Choose a sandbox that allows S3 bucket creation if you have one.
- Use an approved role that can create and delete a lab bucket, inspect its Block Public Access settings, list its objects, and upload, download, and delete the sample object. Use only a bucket you create for this exercise.
- Review regional S3 storage, request, and data transfer pricing. Use one small synthetic file and delete it during this session. [Amazon S3 pricing](https://aws.amazon.com/s3/pricing/)

## Steps

### 1. Create the bucket in the AWS console

1. Sign in to the learning account. Open **Amazon S3 → General purpose buckets → Create bucket** and select your lab Region.
2. Choose a unique bucket name with lowercase letters, numbers, and hyphens. Add a random suffix and leave out personal details. If the console offers an account regional namespace, you can choose it and copy the full name shown after creation. [S3 bucket naming rules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucketnamingrules.html)
3. Keep **ACLs disabled (Bucket owner enforced)**, **Block all public access** enabled, and bucket versioning disabled. Keep the default Amazon S3 managed encryption (**SSE-S3**). Create the bucket without adding a bucket policy.
4. Open the new bucket. On **Permissions**, confirm that **Block all public access** is on. Note the full bucket name and Region code for the next step.

### 2. Verify the CLI session and bucket settings

Use one PowerShell window for the rest of the lab. Change the profile name if you chose a different one in Lab 01.

```powershell
$profileName = 'aws-learning'
aws sso login --profile $profileName
aws sts get-caller-identity --profile $profileName --output json --no-cli-pager
```

Continue after you confirm that the returned identity belongs to the same learning account you used in the console. Keep the output local.

```powershell
$bucketName = Read-Host 'Exact bucket name from the console'
$regionCode = Read-Host 'Bucket Region code, for example ap-south-1'
aws s3api get-public-access-block --bucket $bucketName --profile $profileName --region $regionCode --output json --no-cli-pager
```

Confirm that all four settings in `PublicAccessBlockConfiguration` are `true` before uploading. If the command returns an error, check the bucket name, Region, and the role's access. [AWS CLI reference for GetPublicAccessBlock](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html)

### 3. Upload, download, and compare the file

```powershell
$labDirectory = Join-Path ([System.IO.Path]::GetTempPath()) ("aws-lab02-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $labDirectory -ErrorAction Stop | Out-Null
$originalFile = Join-Path $labDirectory 'sample.txt'
$downloadedFile = Join-Path $labDirectory 'downloaded-sample.txt'
Set-Content -LiteralPath $originalFile -Value 'Synthetic sample for AWS Lab 02' -Encoding utf8 -ErrorAction Stop
$objectUri = "s3://$bucketName/lab-02/sample.txt"

aws s3 cp $originalFile $objectUri --profile $profileName --region $regionCode
if ($LASTEXITCODE -ne 0) { throw 'Upload failed. Check the error before continuing.' }

aws s3 cp $objectUri $downloadedFile --profile $profileName --region $regionCode
if ($LASTEXITCODE -ne 0) { throw 'Download failed. Check the error before continuing.' }

$originalHash = (Get-FileHash -LiteralPath $originalFile -Algorithm SHA256 -ErrorAction Stop).Hash
$downloadedHash = (Get-FileHash -LiteralPath $downloadedFile -Algorithm SHA256 -ErrorAction Stop).Hash
if ($originalHash -ne $downloadedHash) { throw 'The file hashes differ.' }
Write-Output 'PASS: the original and downloaded SHA-256 hashes match.'
```

The matching hashes verify the download. Block Public Access controls public sharing, while your authorized role can still read and write the object. [AWS CLI reference for copying S3 files](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html)

## Validation

- [ ] All four bucket-level Block Public Access settings are `true`.
- [ ] The sample appeared under `lab-02/` in the S3 console.
- [ ] The original and downloaded SHA-256 hashes matched.
- [ ] The bucket was empty before deletion and disappeared from the account's bucket list after deletion.

Record the outcomes in your notes. Keep actual bucket names, account identifiers, and console screenshots out of GitHub.

## Cleanup

1. In the S3 console, open the bucket you created. If the sample object exists, select only `lab-02/sample.txt`, choose **Delete**, and complete the confirmation. Return to the bucket's object list and verify it is empty. If unexpected objects or versions are present, check their ownership before deleting anything else.
2. Return to **General purpose buckets**, select the empty lab bucket, choose **Delete**, and enter its exact name. Refresh the list to verify it is gone. See Step 5 in the [AWS S3 tutorial](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GetStartedWithS3.html).
3. Remove the two local sample files and the temporary lab folder using the variables from the same PowerShell session.

```powershell
foreach ($file in @($originalFile, $downloadedFile)) {
    if (Test-Path -LiteralPath $file -PathType Leaf) {
        Remove-Item -LiteralPath $file -ErrorAction Stop
    }
}
[System.IO.Directory]::Delete($labDirectory)
```

## References

- [Getting started with Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GetStartedWithS3.html)
- [Amazon S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- [Getting started with Amazon S3 · AWS tutorial video](https://www.youtube.com/watch?v=FZCZbPEMlXk)
