from riot_api_python_wrapper import NotFoundError, Platform, RiotClient

with RiotClient() as client:
    account = client.account.by_riot_id("Hide on bush", "KR1", route=Platform.KR)
    print(account)
    print(account.riot_id)

    try:
        client.account.by_riot_id("zzzz no such player", "0000", route=Platform.KR)
    except NotFoundError as error:
        print("Not found as expected: ", error)