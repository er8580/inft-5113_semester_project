# Project Overview
This repository contains the final deliverable for the INFT-5113 final project. Users can upload images of plants and, with AI assistance (the Pl@ntNet model and Gemini), can get an idea of if the plant in the image is poisonous or not. **Any feedback given by this program SHOULD NOT be taken as the truth.**

## Setup and Execution
The .env file of this project intentionally contains empty API key variables.
### API Keys
The .env file of this project intentionally contains empty API key variables.
A Gemini API key can be generated here: https://aistudio.google.com/api-keys
A Pl@ntNet API key can be generated in your dashboard after signing up here: https://my.plantnet.org/ 
Upon generating API keys, put each one in their respective variable in .env.
### Startup Instructions
1. Clone the git repository by running git clone https://github.com/er8580/inft-5113_semester_project.git in the terminal in the directory of choice.
2.	Create a new virtual environment by running python -m venv .venv in the terminal.
3.	Activate the virtual environment by running .\.venv\Scripts\Activate.ps1 in the terminal.
4.	Run pip install -r requirements.txt to install all project requirements.
5.	Run python gui.py to start the application.
    a.	Press the exit button or press the window’s x-button to stop the program.
6.	When finished, run deactivate in the terminal to stop the virtual environment.

## AI Disclosure
AI was used during the development of this application. Details attached in this Milestone's submission on Blackboard.
Additionally, this program contains API calls to Pl@ntNet and Gemini.