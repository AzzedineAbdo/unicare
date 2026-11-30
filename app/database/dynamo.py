import os

import boto3

ENDPOINT = os.environ.get("DYNAMO_ENDPOINT", "http://localhost:8001")
REGION = os.environ.get("AWS_REGION", "ap-south-1")
USERS_TABLE = "UniCareUsers"
COMPLAINTS_TABLE = "UniCareComplaints"


def resource():
    kwargs = {"region_name": REGION}
    if ENDPOINT:
        # Local emulator only. Dummy keys have no value. Never put real keys in code.
        kwargs.update(
            endpoint_url=ENDPOINT,
            aws_access_key_id="local",
            aws_secret_access_key="local",
        )
    return boto3.resource("dynamodb", **kwargs)


def create_tables() -> None:
    db = resource()
    existing = {t.name for t in db.tables.all()}
    if USERS_TABLE not in existing:
        db.create_table(
            TableName=USERS_TABLE,
            KeySchema=[{"AttributeName": "sub", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "sub", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
    if COMPLAINTS_TABLE not in existing:
        db.create_table(
            TableName=COMPLAINTS_TABLE,
            KeySchema=[{"AttributeName": "complaint_id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "complaint_id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )


def seed_users() -> None:
    t = resource().Table(USERS_TABLE)
    for sub, role in [("stu-1", "student"), ("stu-2", "student"),
                      ("staff-1", "staff"), ("staff-9", "staff"),
                      ("admin-1", "admin")]:
        t.put_item(Item={"sub": sub, "role": role})


if __name__ == "__main__":
    create_tables()
    seed_users()
    print("tables:", [t.name for t in resource().tables.all()])