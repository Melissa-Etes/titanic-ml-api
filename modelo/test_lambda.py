from app import handler

event = {
    "body": """{
        "Pclass": 3,
        "Sex": "male",
        "Age": 22,
        "Fare": 7.25,
        "Parch": 0,
        "SibSp": 1,
        "Embarked": "S"
    }"""
}

print(handler(event, None))