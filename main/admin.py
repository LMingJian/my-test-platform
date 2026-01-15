from django.contrib import admin
from main.models import *
# Register your models here.

reg_list = [
    Release_Project, Release_Model, Release_Version, Release_File, 
    Test_Project, Test_Project_Version,
    Test_Project_Structure_Node_H1, Test_Project_Structure_Node_H2, 
    Test_Project_Structure_Node_H3, Test_Project_Structure_Node_H4,
    Test_Project_Structure_Node_H5,
    Bug_Data, Bug_Note, 
    Bug_Tag, Bug_Status, Bug_Type, 
    Case_Data, Test_Report,
    Feedback, Feedback_Rank, Feedback_Chat, Feedback_File
    ]

for each in reg_list:
    admin.site.register(each)
