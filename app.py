
#import necessary libraries
import streamlit as st
import pandas as pd
import re
import emoji
from bs4 import BeautifulSoup
import nltk
from nltk.corpus import stopwords
import contractions
import warnings
warnings.filterwarnings("ignore")


# In[19]:


# Download stopwords
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))


# In[20]:


import re
import pandas as pd
from bs4 import BeautifulSoup
import emoji
import contractions
from nltk.corpus import stopwords

# Keep negations in stopwords
stop_words = set(stopwords.words("english"))
stop_words -= {"no", "nor", "not", "did", "didn't", "don’t", "doesn’t", "wasn’t", "weren’t", "won’t", "wouldn’t", "can’t"}

def clean_text_pipeline(text):
    if pd.isnull(text):
        return ""

    # 1. Remove HTML
    text = BeautifulSoup(text, "html.parser").get_text()

    # 2. Remove Emojis
    text = emoji.replace_emoji(text, replace='')

    # 3. Expand contractions
    text = contractions.fix(text)

    # 4. Normalize repeated characters: 3+ → 2 (so "sooooon" → "soon", "baaad" → "bad")
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)

    # 5. Remove non-alphabetic but keep spaces
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)

    # 6. Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()

    # 7. Lowercase
    text = text.lower()

    # 8. Remove stopwords but keep negations
    tokens = [w for w in text.split() if w not in stop_words]

    return " ".join(tokens).strip()


# In[21]:


# ---------- Streamlit App ----------------
st.title("Comment Cleaning Tool")

uploaded_file = st.file_uploader("Upload Excel or CSV", type=["xlsx", "csv"])

if uploaded_file is not None:
    # Read input file
    if uploaded_file.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)

    if "Comment" not in df.columns:
        st.error("Input file must have a 'Comment' column")
    else:
        df["WordCount_Before"] = df["Comment"].apply(lambda x: len(str(x).split()))
        df["Cleaned_Comment"] = df["Comment"].apply(clean_text_pipeline)
        df["WordCount_After"] = df["Cleaned_Comment"].apply(lambda x: len(str(x).split()))
        df["Cleaning_Flag"] = df["Cleaned_Comment"].apply(lambda x: "Success" if str(x).strip() else "Fail")

        st.subheader("Preview of Cleaned Data")
        st.dataframe(df.head(20))

        # Download cleaned data
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Cleaned CSV",
            data=csv,
            file_name="cleaned_comments.csv",
            mime="text/csv"
        )


# In[ ]:




