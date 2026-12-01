# Lab 05 · Read DynamoDB items with GetItem, Query, and Scan

## Goal

Create a small DynamoDB inventory table, look up one item by its full primary key, and see how a `Query` and a filtered `Scan` can return the same items while reading different numbers of rows.

## Prerequisites

- Complete [Lab 01](../01-account-and-cli/README.md) and use its Windows PowerShell, AWS CLI v2, and named SSO profile. Use the same learning account and AWS Region in the console and CLI.
- For the live exercise, use an approved role that can create, inspect, and delete the lab table and perform `PutItem`, `GetItem`, `Query`, and `Scan` on it. Use your own disposable table.
- Review your Region's on-demand request and storage rates. This exercise uses three small synthetic items and a few reads. Clean up during the same session. [DynamoDB pricing](https://aws.amazon.com/dynamodb/pricing/)
- To work offline, predict each result using the sample data and record the live checks as pending. [DynamoDB Local setup](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBLocal.html)

## Steps

### 1. Choose keys for the two lookups

The table has a composite primary key. The **partition key**, `category`, groups items such as stationery. The **sort key**, `itemId`, distinguishes items in the same category and determines their order within a query. The pair uniquely identifies one item. This three-row schema is for practice. For a production table, also consider how evenly your partition key distributes traffic. [DynamoDB core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)

### 2. Create the table and add the sample data

1. In the DynamoDB console, select your lab Region and go to **Tables → Create table**. Enter `lab-05-inventory` as the table name, `category` as the **String** partition key, and `itemId` as the **String** sort key. If the name is taken, choose a new name for this lab and use it throughout. [Create a DynamoDB table](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/getting-started-step-1.html)
2. Review the table settings. Use **On-demand** capacity and the **Standard** table class. This disposable table needs no secondary indexes, replicas, or backups. Leave deletion protection off where your sandbox allows it. Create the table and wait for **Active**.
3. Select the table and choose **Explore table items → Create item**. Add each row below as a separate item. `category` and `itemId` are strings. Add `quantity` as a **Number** for each row. [Write data to DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/getting-started-step-2.html)

| category | itemId | quantity |
| --- | --- | ---: |
| stationery | notebook | 8 |
| stationery | pencil | 12 |
| tools | ruler | 5 |

### 3. Set the profile and Region in PowerShell

Keep the same PowerShell window open for the remaining steps. If you chose another profile name, change `aws-learning` to match.

```powershell
$profileName = 'aws-learning'
$tableName = Read-Host 'Exact name of the table you created'
$regionCode = Read-Host 'Table Region code, for example ap-south-1'

aws sso login --profile $profileName
aws sts get-caller-identity --profile $profileName --output json --no-cli-pager

$readOptions = @('--table-name', $tableName, '--profile', $profileName,
    '--region', $regionCode, '--consistent-read', '--output', 'json', '--no-cli-pager')
```

Check the returned account and role privately before running the reads. `@readOptions` passes the same table, profile, Region, and read settings to each command. For this immediate read-after-write exercise, the commands request strongly consistent reads on the base table.

### 4. Retrieve a single item with GetItem

```powershell
aws dynamodb get-item @readOptions --key 'category={S=stationery},itemId={S=pencil}'
```

Expect one `Item` with `itemId` set to `pencil` and quantity `12`. The CLI's `S` and `N` markers mean String and Number. `GetItem` requires both key values for this table. A valid key pair that has no match returns no `Item`. [GetItem command reference](https://docs.aws.amazon.com/cli/latest/reference/dynamodb/get-item.html)

### 5. Query one category and compare a filtered Scan

```powershell
$categoryExpression = '#cat = :category'
$categoryName = '#cat=category'
$categoryValue = ':category={S=stationery}'

aws dynamodb query @readOptions --key-condition-expression $categoryExpression --expression-attribute-names $categoryName --expression-attribute-values $categoryValue
aws dynamodb scan @readOptions --filter-expression $categoryExpression --expression-attribute-names $categoryName --expression-attribute-values $categoryValue
```

`#cat` names the partition-key attribute and `:category` stands for the string value you are matching.

| Operation | What to look for |
| --- | --- |
| Query | `notebook`, then `pencil` in sort-key order. Expect `Count = 2` and `ScannedCount = 2` for these three sample items. |
| Filtered Scan | The same two matching items. Expect `Count = 2` and `ScannedCount = 3` because DynamoDB reads the table items before applying the filter. |

Use `Query` when you know the partition key and want its matching items. Use a `Scan` when you deliberately need to read across the table and have checked the read cost. Use the counts to explain why filtering a scan can return fewer items without reducing the items it reads. [Query key conditions](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.KeyConditionExpressions.html) · [Scan filters and counts](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Scan.html)

## Validation

- [ ] `GetItem` returned the pencil and quantity 12.
- [ ] `Query` returned the two stationery items in sort-key order.
- [ ] I can explain the difference between `Count` and `ScannedCount`.
- [ ] I verified removal of the lab table if I created it.

Record the results or mark the live checks as pending. Keep account identifiers, role ARNs, and console screenshots in private notes.

## Cleanup

In the DynamoDB console, return to **Tables** in the lab Region. Select only the table you created for this exercise, choose **Delete**, and complete the confirmation. This removes the table and all three sample items. Refresh the list until the table is gone. [Delete a DynamoDB table](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/getting-started-step-6.html)

## References

- [Getting started with DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GettingStartedDynamoDB.html)
- [Working with DynamoDB queries](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.html)
- [What is Amazon DynamoDB? · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=kxW3-k7NXwo)
