from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from main import models

@login_required()
def view_version(request):
    id = request.GET.get('id', '')
    if id == '':
        project_list = models.Test_Project.objects.exclude(show_bug=False).exclude(show_case=False).order_by('-create_time')
        return render(request, 'version-index.html', context={'project_list': project_list})
    version = models.Test_Project_Version.objects.filter(father_id=id).order_by('-create_time')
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

def api_get_versionCount(request):
    """获取版本计数"""
    if request.method == 'GET':
        flag = request.GET.get('flag', '')
        if flag == '0':
            pid = request.GET.get('pid', '')
            project = models.Test_Project.objects.get(id=pid)
            version = models.Test_Project_Version.objects.filter(father=project)
            temp = {}
            temp[f'{project.id}'] = len(version)
            return my_response({'status': 10000, 'message': temp})            
        elif flag == '1':
            project_list = models.Test_Project.objects.exclude(show_bug=False).exclude(show_case=False)
            temp = {}
            for each in project_list:
                version = models.Test_Project_Version.objects.filter(father=each)
                temp[f'{each.id}'] = len(version)
            return my_response({'status': 10000, 'message': temp})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
        
def api_modify_versionData(request):
    if request.method == "POST":
        vid = request.POST.get('vid', '')
        title = request.POST.get('title', '')
        note = request.POST.get('note', '')
        version = models.Test_Project_Version.objects.get(id=vid)
        version.name = title
        version.note = note
        version.save()
        return my_response({'status': 10000, 'message': 'Success'})

def api_modify_versionStatus(request):
    if request.method == "GET":
        vid = request.GET.get('vid', '')
        version = models.Test_Project_Version.objects.get(id=vid)
        status = version.status
        if status:
            version.status = False
            version.save()
        else:
            version.status = True
            version.save()
        return my_response({'status': 10000, 'message': 'Success'})
    
def get_version_data(request):
    if request.method == "GET":
        vid = request.GET.get('vid', '')
        version = models.Test_Project_Version.objects.get(id=vid)
        return my_response({'status': 10000, 'title': version.name, 'note': version.note})
