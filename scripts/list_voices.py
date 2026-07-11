import asyncio
import edge_tts


async def main() -> None:
    voices = await edge_tts.list_voices()
    prefer = (
        "Andrew",
        "Brian",
        "Christopher",
        "Eric",
        "Guy",
        "Roger",
        "Ryan",
        "Aria",
        "Jenny",
        "Michelle",
        "Emma",
        "Sonia",
        "Natasha",
        "Davis",
        "Tony",
        "Ava",
        "EmmaMultilingual",
        "AndrewMultilingual",
    )
    for v in voices:
        if not v["Locale"].startswith("en-"):
            continue
        if "Neural" not in v["ShortName"]:
            continue
        if any(x in v["ShortName"] for x in prefer):
            print(f"{v['ShortName']:42} {v['Gender']:8} {v['Locale']}")


if __name__ == "__main__":
    asyncio.run(main())
