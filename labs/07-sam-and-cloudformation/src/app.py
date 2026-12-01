def lambda_handler(event, context):
    item = event["item"]
    print("Lab 07 receipt processed")
    return {"item": item, "received": True}
