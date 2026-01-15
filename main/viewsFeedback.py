import base64
import datetime
import os
import uuid
from django.http import JsonResponse
from django.shortcuts import render
from main import models

def view_feedback(request):
    id = request.GET.get('id', '')
    if id == '':
        project_list = models.Test_Project.objects.exclude(show_bug=False).exclude(show_case=False).order_by('-create_time')
        return render(request, 'feedback-index.html', context={'project_list': project_list})
    project = models.Test_Project.objects.get(id=id)
    feedback = models.Feedback.objects.filter(project=project).order_by('rank', '-create_time')
    length = len(feedback)
    rank = models.Feedback_Rank.objects.all()
    version = models.Test_Project_Version.objects.filter(father=project)[:10]
    content = {
        'p_name': project.name,
        'version': version,
        'feedback': feedback,
        'length': length,
        'rank': rank,
    }
    return render(request, 'feedback.html', content)

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def api_get_feedbackCount(request):
    if request.method == 'GET':
        flag = request.GET.get('flag', '')
        if flag == '0':
            pid = request.GET.get('pid', '')
            project = models.Test_Project.objects.get(id=pid)
            feedback = models.Feedback.objects.filter(project=project).exclude(rank__name='关闭')
            temp = {}
            temp[f'{project.id}'] = len(feedback)
            return my_response({'status': 10000, 'message': temp})            
        elif flag == '1':
            project_list = models.Test_Project.objects.exclude(show_bug=False).exclude(show_case=False)
            temp = {}
            for each in project_list:
                feedback = models.Feedback.objects.filter(project=each).exclude(rank__name='关闭')
                temp[f'{each.id}'] = len(feedback)
            return my_response({'status': 10000, 'message': temp})
        else:
            return my_response({'status': 10001, 'message': 'error'})

def api_add_feedback(request):
    if request.method == 'POST':
        project_id = request.POST.get('project', '')
        department = request.POST.get('department', '')
        user = request.POST.get('user', '')
        content = request.POST.get('content', '')
        rank_id = request.POST.get('rank', '')
        version_id = request.POST.get('version', '')
        file_list = request.POST.get('file', '')
        project = models.Test_Project.objects.get(id=project_id)
        rank = models.Feedback_Rank.objects.get(id=rank_id)
        version = models.Test_Project_Version.objects.get(id=version_id)
        models.Feedback.objects.create(project=project, department=department, user=user, content=content, rank=rank, version=version, file=file_list)
        return my_response({'status': 10000, 'message': 'success'})

def api_add_feedbackChat(request):
    if request.method == 'POST':
        feedback_id = request.POST.get('feedback', '')
        department = request.POST.get('department', '')
        user = request.POST.get('user', '')
        content = request.POST.get('content', '')
        feedback = models.Feedback.objects.get(id=feedback_id)
        models.Feedback_Chat.objects.create(father=feedback, department=department, user=user, content=content)
        return my_response({'status': 10000, 'message': 'success'})

def api_get_feedbackChat(request):
    if request.method == 'GET':
        feedback_id = request.GET.get('feedback', '')
        feedback = models.Feedback.objects.get(id=feedback_id)
        chat = models.Feedback_Chat.objects.filter(father=feedback)
        data_header = []
        data_content = []
        for each in chat:
            header = f'{each.department}, {each.user}, {(each.create_time + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M")}'
            content = each.content
            data_header.append(header)
            data_content.append(content)
        return my_response({'status': 10000, 'header': data_header, 'content': data_content})

def api_change_feedbackStatus(request):
    if request.method == 'GET':
        feedback_id = request.GET.get('feedback', '')
        status_id = request.GET.get('status', '')
        feedback = models.Feedback.objects.get(id=feedback_id)
        status = models.Feedback_Rank.objects.get(id=status_id)
        feedback.rank = status
        feedback.save()
        return my_response({'status': 10000, 'message': 'success'})

def api_upload_feedback(request):
    if request.method == 'POST':
        src = request.POST.get('src', '')
        fid = request.POST.get('fid', '')
        if src != '':
            src_data = src.split(',')[1]
            img_data = base64.b64decode(src_data)
            file_name = '{}.{}'.format(uuid.uuid4().hex[:10], 'png')
            absolute_file_path = os.path.join('main/media/feedback', file_name)
            directory = os.path.dirname(absolute_file_path)
            if not os.path.exists(directory):
                os.makedirs(directory)
            with open(absolute_file_path, 'wb+') as destination:
                destination.write(img_data)
            flag = models.Feedback_File.objects.create(uuid=file_name)
            if fid != '':
                feedback = models.Feedback.objects.get(id=fid)
                if feedback.file != '':
                    feedback.file = feedback.file + f',{flag.id}' 
                else:
                    feedback.file = f'{flag.id}'
                feedback.save()
            return my_response({'status': 10000, 'message': flag.id})
        else:
            return my_response({'status': 10001, 'message': 'fail'})

def api_get_feedbackFile(request):
    if request.method == 'GET':
        fid = request.GET.get('fid', '')
        feedback = models.Feedback.objects.get(id=fid)
        file_flag = feedback.file
        if file_flag == '':
            return my_response({'status': 10001, 'message': '空'})
        file_list = file_flag.split(',')
        result = []
        for each in file_list:
            result.append(models.Feedback_File.objects.get(id=each).uuid)
        return my_response({'status': 10000, 'message': result})
