def prompt_user_for_fields(fields):
    print("\n📋 Available Fields:\n")

    for i, f in enumerate(fields, start=1):
        print(f"{i}. {f['label']} ({f['api_name']}) [{f['type']}]")

    raw = input(
        "\nEnter field numbers to analyze (comma-separated, e.g. 1,5,10): "
    )

    selected_indexes = [int(i.strip()) - 1 for i in raw.split(",")]

    selected_fields = [fields[i]["api_name"] for i in selected_indexes]

    return selected_fields
