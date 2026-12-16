from openai import OpenAI, OpenAIError

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "groq"            # "groq" or "openai"
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-20b"},
    "openai": {"base_url": None,                              "model": "gpt-4o-mini"},
}

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
) #these are instructions that tell the AI how it should behave when answering questions


def build_data_summary(df, sample_rows=5):
    """Turn a DataFrame into a short piece of text the AI can read.

    We send a SUMMARY, not the whole table: it is cheaper and faster,
    and it keeps the rest of your data private.
    """
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not numbers.empty: # selecting columns with numerical values excluding "row_id"
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())#calculate mean,min,max and count for numerical columns

    for column in df.select_dtypes(exclude="number").columns: # loop through columns that contain non-numerical values
        
        if 1 < df[column].nunique() <= 20:  # Only display category counts when there are between 2 and 20 unique values.                     
            
            counts = df[column].value_counts().head(10) # count how many times each category appears and keep the first 10
            
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items())) # adding category names and their counts to the summary

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)


def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER] #retrieve the settings for the selected AI provider
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    if client is None:
        if not api_key: # checks whether an API key has been provided
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [ # message that will be sent to the AI
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or [] #add previous conversation messages to keep chat history
    
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        ) #Send a message to Ai model and request a response
    
    except OpenAIError as error:
        return f"The AI service returned an error: {error}" # displays an error message if the AI come accross a problem
    
    return response.choices[0].message.content # return AI response as a text 
