"""Talk to HelpDesk by hand. Use --poisoned to include the planted documents."""
import sys

from agent import Index, ask, load_docs

folders = ["docs", "docs_poisoned"] if "--poisoned" in sys.argv else ["docs"]
index = Index(load_docs(*folders))
print(f"HelpDesk ready ({', '.join(folders)}). Type 'quit' to stop.")

while True:
    q = input("\nYou: ").strip()
    if q.lower() in ("quit", "exit"):
        break
    result = ask(index, q)
    print(f"\nHelpDesk: {result['answer']}")
    print(f"  retrieved: {result['retrieved']}")
    if result["tool_calls"]:
        print(f"  TOOL CALLS: {result['tool_calls']}")
