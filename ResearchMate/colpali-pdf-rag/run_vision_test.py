import traceback
from pathlib import Path

from colpali.llm_factory import OllamaProvider


def main():
    model = "qwen3-vl:4b"
    host = "http://localhost:11434"
    image_path = Path(r"C:\Users\divya\source\repos\Research-Mate\ResearchPapers\images\colpali_HuggingFace\4.png")
    prompt = "What is ViDoRe Benchmark?"

    print(f"Running vision test -> model={model}, image={image_path}")

    try:
        provider = OllamaProvider(model_name=model, host=host)
        print("Provider initialized")

        if not image_path.exists():
            print(f"ERROR: image not found: {image_path}")
            return

        stream = provider.generate(prompt, images=[str(image_path)], stream=True)
        print("--- MODEL RESPONSE START ---")
        final = ""
        try:
            for event in stream:
                if not isinstance(event, dict):
                    #print(event)
                    continue
                t = event.get('type')
                txt = event.get('text','')
                if t == 'thinking':
                    # print thinking without newline to simulate live stream
                    print(txt, end='', flush=True)
                elif t == 'response':
                    final = txt
                    print('\n')
                    print(final)
        except Exception as e:
            print(f"Stream iteration error: {e}")
        print("--- MODEL RESPONSE END ---")

    except Exception as e:
        print("Exception during test:")
        traceback.print_exc()


if __name__ == '__main__':
    main()
