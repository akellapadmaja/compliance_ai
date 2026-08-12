import re 

class DocumentCleaner:

    def clean(self, text):

        # Normalize line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Replace tabs with a single space
        text = re.sub(r"\t+", " ", text)

        # Remove multiple spaces
        text = re.sub(r"[ ]{2,}", " ", text)

        # Remove trailing spaces from each line
        text = re.sub(r"[ \t]+\n", "\n", text)

        # Collapse multiple blank lines into one
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove leading/trailing whitespace
        text = text.strip()

        return text