import os
import zipfile

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from main import models

# Create your views here.
@login_required()
def view_setting(request):
    project = models.Project.objects.all()
    content = {
        'project': project,
    }
    return render(request, 'setting.html', content)

def view_version(request):
    id = request.GET.get('id', '')
    if id == '':
        project_list = models.Project.objects.exclude(if_bug=0).order_by('-create_time')
        return render(request, 'version-index.html', context={'project_list': project_list})
    version = models.Version.objects.filter(father_id=id).order_by('-create_time')
    content = {}
    for each in version:
        note = each.note
        temp = []
        if note:
            temp = note.split('\n')
        content[each] = temp
    return render(request, 'version.html', context={'content': content})

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def api_create_user(request):
    """创建用户"""
    if request.method == 'POST':
        sid = request.POST.get('sid', '')
        name = request.POST.get('name', '')
        password = request.POST.get('password', '')
        if name != '' and sid == '1':
            User.objects.create_user(username=name, password=password)
            return my_response({'status': 10000, 'message': 'Success'})
        else:
            return my_response({'status': 10001, 'message': 'Fail'})


def api_delete_session(request):
    """删除 Cookie"""
    if request.method == 'DELETE':
        request.session.flush()
        return my_response({'status': 10000, 'message': 'Success'})
    
def api_get_projectStatus(request):
    """获取项目数据收集状态"""
    if request.method == "GET":
        project_id = request.GET.get('pid', '')
        project = models.Project.objects.get(id=project_id)
        bug_status = project.if_bug
        case_status = project.if_case
        return my_response({'status': 10000, 'message': {'bug': bug_status, 'case': case_status}})
    
def api_modify_projectStatus(request):
    """变更项目数据收集状态"""
    if request.method == "POST":
        project_id = request.POST.get('pid', '')
        bug_status = request.POST.get('bug', '')
        case_status = request.POST.get('case', '')
        project = models.Project.objects.get(id=project_id)
        project.if_bug = bug_status
        project.if_case = case_status
        project.save()
        return my_response({'status': 10000, 'message': 'Success'})

@csrf_exempt  
def api_upload_report(request):
    """上传报告"""
    if request.method == "POST":
        report_name = request.POST.get('report_name', '')
        report_uploader = request.POST.get('report_uploader', '')
        if report_name == '' or report_uploader == '':
            return my_response({'status': 10001, 'message': 'Parameter Error'})
        file_data = request.FILES
        if len(file_data) > 0:
            file = file_data.get('avatar')
            flag = handle_uploaded_report(file, report_name)
            if flag == 0:
                return my_response({'status': 10002, 'message': 'File type Error'})
            # 写入数据库
            zip_path = os.path.join('main/media/allure', report_name)
            zip_org = zipfile.ZipFile(zip_path)
            zip_org.extractall(path=zip_path.replace('.zip', ''))
            zip_org.close()
            os.remove(zip_path)
            models.Test_Project.objects.create(name=report_name.replace('.zip', ''), uploader=report_uploader)
            return my_response({'status': 10000, 'message': 'Upload Success'})
        else:
            return my_response({'status': 10003, 'message': 'File is Null'})
        
def handle_uploaded_report(file, report_name):
    """上传报告实例"""
    ext = file.name.split('.')[-1]
    if ext not in ['zip']:
        return 0
 
    # file path relative to 'media' folder
    absolute_file_path = os.path.join('main/media/allure', report_name)
 
    directory = os.path.dirname(absolute_file_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    with open(absolute_file_path, 'wb+') as destination:
        # Size, in bytes, The default is 64*2^10 bytes, or 64 KB
        for chunk in file.chunks():
            destination.write(chunk)

    return 1

def api_get_versionCount(request):
    """获取版本计数"""
    if request.method == 'GET':
        flag = request.GET.get('flag', '')
        if flag == '0':
            pid = request.GET.get('pid', '')
            project = models.Project.objects.get(id=pid)
            version = models.Version.objects.filter(father=project)
            temp = {}
            temp[f'{project.id}'] = len(version)
            return my_response({'status': 10000, 'message': temp})            
        elif flag == '1':
            project_list = models.Project.objects.exclude(if_bug=0)
            temp = {}
            for each in project_list:
                version = models.Version.objects.filter(father=each)
                temp[f'{each.id}'] = len(version)
            return my_response({'status': 10000, 'message': temp})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
        
def api_modify_versionData(request):
    if request.method == "POST":
        vid = request.POST.get('vid', '')
        title = request.POST.get('title', '')
        note = request.POST.get('note', '')
        version = models.Version.objects.get(id=vid)
        version.name = title
        version.note = note
        version.save()
        return my_response({'status': 10000, 'message': 'Success'})

def api_modify_versionStatus(request):
    if request.method == "GET":
        vid = request.GET.get('vid', '')
        version = models.Version.objects.get(id=vid)
        status = version.status
        if status == '启用':
            version.status = '终止'
            version.save()
        else:
            version.status = '启用'
            version.save()
        return my_response({'status': 10000, 'message': 'Success'})
    
def get_version_data(request):
    if request.method == "GET":
        vid = request.GET.get('vid', '')
        version = models.Version.objects.get(id=vid)
        return my_response({'status': 10000, 'title': version.name, 'note': version.note})
