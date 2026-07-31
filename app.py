#===========LOAD MODULES==================
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
import langchain
from langchain.agents import create_agent
from tavily import TavilyClient
import pytesseract as pyt
import streamlit as st
import os
import time
from PIL import Image
import pandas as pd
import numpy as np

# To show web-app: complete page layout
st.set_page_config(layout="wide")

# To Give Title
st.title("AI RESUME GENERATOR")
st.write("""This app helps users build a customized Professional Resume with the Latest Job Application Links""")

st.image("https://raw.githubusercontent.com/Mihikaaaaa/AI-AGENT-RESUME/refs/heads/main/bg.png")

st.sidebar.title("Fill Important Deails")
st.sidebar.image("https://raw.githubusercontent.com/Mihikaaaaa/AI-AGENT-RESUME/refs/heads/main/bg.png")




#=============API KEYS==============
GOOGLE_API_KEY = st.sidebar.text_input("GEMINI-API", type= "password")
GROQ_API_KEY = st.sidebar.text_input("GROQ-API", type= "password")
TAVILY_API_KEY = st.sidebar.text_input("TAVILY-API", type= "password")

all_API= [TAVILY_API_KEY, GROQ_API_KEY, GOOGLE_API_KEY]
if not all(all_API):
    st.error("MUST GIVE REQUIRED API-KEYS")
    st.stop()
elif all(all_API):
    st.success("API KEYS ARE LOADED SUCCESSFULLY!!")
    #==============MODEL===============
    model= ChatGoogleGenerativeAI(
    model = 'gemini-3.5-flash-lite',
    google_api_key = GOOGLE_API_KEY
    )
else:
    st.info("PASS ALL THE API-KEYS")

# MULTISELECT OPTION
options= ["Delhi", "Mumbai", "Pune", "Bangalore", "Gurugram/Gurgaon"]
location = st.sidebar.multiselect("Select Location", options = options)
profile_op = ["Data Analyst", "AI Engineer", "Gen AI Developer", "Full-Stack Dev", "Data Scientist"]
profile = st.sidebar.multiselect("Select Job Profile", options= profile_op)

#=====================GET USER INFO==================
st.markdown("""### GET USER INFO""")
user_info= st.text_area("""Write your Resume Description: """)


# response = model.invoke("Hello Buddy!")
# response.content[-1]['text']


def search_latest_news_jobs(query):
  """This Function helps to fetch latest news or jobs related article using tavily"""
  client = TavilyClient(
      api_key = TAVILY_API_KEY)
  response = client.search(query)
  return response

#==============AGENT CREATION===========
agent = create_agent(
    model = model,
    tools = [search_latest_news_jobs])
# agent


def main_agent(agent, query):
  """This is the main agent, or leader agent orchestrate sub agents"""

  # Giving prompts to create detailed prompts for code generation
  prompt= """You are an AI assistant and below given is a prompt, your task is to give detailed prompt for this.
  You are a professional Resume generator where user will give their personal information, you have to create a detailed Resume
  for students or professional one, it must be with Dynamic UI and UX and, with advanced CSS Professional Designing. Make sure
  to give output in HTML Format only no markdowns allowed and make the resume asthetically aligned in dark themes
  include colours like beige, light red, white, pink revolve around these colour palette but make the background of the resume in light theme colours only"""

  response = agent.invoke({'messages': [{'role': 'user','content': prompt}]})
  detailed_prompt = response['messages'][-1].content[-1]['text']

  # SAVE PROMPT using File Handling

  with open('prompt.txt', 'w') as f:
     f.write(detailed_prompt)

  user_details = f"""Below Given is a user details generate Resume based on that, if not given keep:
  Default Resume: Python Developer
  user details: {query}"""
  final_prompt= prompt + detailed_prompt + user_details

# CODE GENERATION

  response= agent.invoke({'messages':[{'role': 'user', 'content': final_prompt}]})
  code = response['messages'][-1].content[-1]['text']

  return code

#================Calling Main Agent=======
# code = main_agent(agent, "MIHIKA SRIVASTAVA, IITM BCA STUDENT, ASPIRING GEN AI EXPERT")
# from IPython import display as DISPLAY
# DISPLAY.HTML(code)


def get_jobs(agent,Location = "Noida, Delhi", Profile = "Data Analysts, AI Engineer"):

  Location = ", ".join(Location) if Location else "Noida, Delhi"
  Profile = ", ".join(Profile) if Profile else "Data Analysts, AI Engineer"

  prompt = f"""Based on user given Job profile, fetch latest jobs or job apply article using Naukri, Linkedin, Indeed, or all popular Job apply platforms,
  Show Results with JOB PROFILE NAME, LOCATION, SALARY, COMPANY NAME, SHOW jobs only related to given
  {Location} and {Profile}. Output must be in Professional HTML Naukri theme cards with Dynamic Design, Show atleast Top 10-20 results with direct apply link"""

  response = agent.invoke({'messages':[{'role': 'user','content': prompt}]})
  code = response['messages'][-1].content[-1]['text']

  return code


# code = get_jobs(agent)
# DISPLAY.HTML(code)

def extract_html(text):
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("html"):
            text = text[4:]
    return text.strip()
    

if st.button("Generate Resume"):
    with st.spinner("Agent Running"):
        try:
            code = main_agent(agent, user_info)
        except Exception as e:
            st.error(f"Resume generation failed. Please check your API keys are correct and active.\n\nDetails: {e}")
            st.stop()

        st.html(extract_html(code), width="stretch")
        st.divider() # to give horizontal div

        try:
            job_code = get_jobs(agent, location, profile)
        except Exception as e:
            st.error(f"Job search failed. Please check your Tavily API key is correct and active.\n\nDetails: {e}")
            st.stop()

        st.html(extract_html(job_code), width="stretch")
