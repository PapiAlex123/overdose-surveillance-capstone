import ollama

# ============================================================
# 1. MOCK DATASET
# ============================================================

events = [
    {"location": "Dallas", "count": 12},
    {"location": "Dallas", "count": 8},
    {"location": "Garland", "count": 5},
    {"location": "Garland", "count": 7},
    {"location": "Plano", "count": 3},
]


# ============================================================
# 2. PYTHON ANALYTICS TOOL
# ============================================================

def summarize_events(group_by="location"):
    summary = {}

    for event in events:
        key = event[group_by]
        summary[key] = summary.get(key, 0) + event["count"]

    return summary


# ============================================================
# 3. TOOL DEFINITION FOR QWEN
# ============================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "summarize_events",
            "description": (
                "Calculate total event counts grouped by location "
                "from the mock dataset."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "group_by": {
                        "type": "string",
                        "enum": ["location"],
                        "description": "The field to group events by.",
                    }
                },
                "required": ["group_by"],
            },
        },
    }
]


# ============================================================
# 4. ORIGINAL PROOF-OF-CONCEPT TEST
# ============================================================

print("\n==========================================")
print("ORIGINAL TOOL-CALLING TEST")
print("==========================================")

messages = [
    {
        "role": "user",
        "content": (
            "Use the analytics tool to calculate the total event "
            "counts for each location. Which location has the highest count?"
        ),
    }
]

# First call: Qwen decides whether to call the tool
response = ollama.chat(
    model="qwen3:4b",
    messages=messages,
    tools=tools,
)

print("\n--- Qwen's initial response ---")
print(response.message)

# Execute the tool if Qwen calls it
if response.message.tool_calls:

    for tool_call in response.message.tool_calls:

        tool_name = tool_call.function.name
        arguments = tool_call.function.arguments

        print("\n--- Tool called ---")
        print(f"Tool: {tool_name}")
        print(f"Arguments: {arguments}")

        if tool_name == "summarize_events":

            result = summarize_events(**arguments)

            print("\n--- Python tool result ---")
            print(result)

            # Send the tool result back to Qwen
            messages.append(response.message)

            messages.append(
                {
                    "role": "tool",
                    "name": tool_name,
                    "content": str(result),
                }
            )

    # Second call: Qwen generates its grounded answer
    final_response = ollama.chat(
        model="qwen3:4b",
        messages=messages,
    )

    print("\n--- Qwen's final answer ---")
    print(final_response.message.content)

else:
    print("\nQwen did not call the tool.")


# ============================================================
# 5. AGENT V0 EVALUATION - 10 TEST QUESTIONS
# ============================================================

test_questions = [
    "Which location has the highest event count?",
    "What is the total event count for each location?",
    "Which location has the lowest event count?",
    "How many events occurred in Dallas?",
    "How many events occurred in Garland?",
    "How many events occurred in Plano?",
    "What is the total number of events across all locations?",
    "Rank the locations from highest to lowest event count.",
    "How much higher is Dallas than Garland?",
    "Is Plano the location with the most events?",
]


# ============================================================
# 6. RUN EVALUATION
# ============================================================

print("\n\n==========================================")
print("AGENT V0 EVALUATION")
print("==========================================")

evaluation_results = []

for i, question in enumerate(test_questions, start=1):

    print(f"\n\n========== TEST {i}/10 ==========")
    print(f"Question: {question}")

    test_messages = [
        {
            "role": "user",
            "content": question,
        }
    ]

    tool_called = False
    correct_tool = False
    correct_arguments = False
    tool_result = None
    final_answer = None

    # --------------------------------------------------------
    # First LLM call: tool selection
    # --------------------------------------------------------

    test_response = ollama.chat(
        model="qwen3:4b",
        messages=test_messages,
        tools=tools,
    )

    # --------------------------------------------------------
    # Check tool call
    # --------------------------------------------------------

    if test_response.message.tool_calls:

        tool_called = True

        # Add Qwen's tool-call message to conversation
        test_messages.append(test_response.message)

        for tool_call in test_response.message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            print(f"\nTool selected: {tool_name}")
            print(f"Arguments: {arguments}")

            # Check whether the correct tool was selected
            if tool_name == "summarize_events":
                correct_tool = True

            # Check whether arguments are valid
            if (
                tool_name == "summarize_events"
                and arguments.get("group_by") == "location"
            ):
                correct_arguments = True

            # ------------------------------------------------
            # Execute Python analytics tool
            # ------------------------------------------------

            if tool_name == "summarize_events":

                tool_result = summarize_events(**arguments)

                print(f"Python result: {tool_result}")

                # Send Python result back to Qwen
                test_messages.append(
                    {
                        "role": "tool",
                        "name": tool_name,
                        "content": str(tool_result),
                    }
                )

        # ----------------------------------------------------
        # Second LLM call: generate final answer
        # ----------------------------------------------------

        final_test_response = ollama.chat(
            model="qwen3:4b",
            messages=test_messages,
        )

        final_answer = final_test_response.message.content

        print("\nQwen's final answer:")
        print(final_answer)

    else:

        print("\nQwen did NOT call a tool.")

        final_answer = test_response.message.content

        print("\nQwen's response:")
        print(final_answer

        )

    # --------------------------------------------------------
    # Record evaluation result
    # --------------------------------------------------------

    evaluation_results.append(
        {
            "test_number": i,
            "question": question,
            "tool_called": tool_called,
            "correct_tool": correct_tool,
            "correct_arguments": correct_arguments,
            "tool_result": tool_result,
            "final_answer": final_answer,
        }
    )


# ============================================================
# 7. EVALUATION SUMMARY
# ============================================================

print("\n\n==========================================")
print("EVALUATION SUMMARY")
print("==========================================")

total_tests = len(evaluation_results)

tool_call_count = sum(
    result["tool_called"]
    for result in evaluation_results
)

correct_tool_count = sum(
    result["correct_tool"]
    for result in evaluation_results
)

correct_arguments_count = sum(
    result["correct_arguments"]
    for result in evaluation_results
)

print(f"Total tests: {total_tests}")
print(f"Tool calls made: {tool_call_count}/{total_tests}")
print(f"Correct tools selected: {correct_tool_count}/{total_tests}")
print(f"Correct arguments: {correct_arguments_count}/{total_tests}")

print("\n--- Individual Results ---")

for result in evaluation_results:

    print(f"\nTest {result['test_number']}: {result['question']}")
    print(f"Tool called: {result['tool_called']}")
    print(f"Correct tool: {result['correct_tool']}")
    print(f"Correct arguments: {result['correct_arguments']}")
    print(f"Tool result: {result['tool_result']}")