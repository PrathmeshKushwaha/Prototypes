from hf_client import HFClient

hf = HFClient()
reply = hf.generate("What is machine learning?")
print(reply)
