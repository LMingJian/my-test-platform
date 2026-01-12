import os
from urllib import parse
import uuid
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from main import models


def view_release(request):
    id = request.GET.get('id', '')
    if id == '':
        release_model = models.Release_Model.objects.all().order_by('-create_time')
        release_project = models.Release_Project.objects.all().order_by('order')
        return render(request, 'release-index.html', context={'release_project': release_project, 'release_model': release_model})
    release = models.Release_Model.objects.get(id=id)
    version = models.Release_Version.objects.filter(father=release).order_by('-create_time')
    content = {
        'release': release,
        'version': version,
    }
    return render(request, 'release.html', content)

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def add_release_project(request):
    """创建软件发行项目"""
    if request.method == "POST":
        name = request.POST.get('project_name', '')
        if name != '':
            order = len(models.Release_Project.objects.all()) + 1
            project = models.Release_Project.objects.create(name=name, order=order)
            return my_response({'status': 10000, 'message': name, 'id': project.id})
        else:
            return my_response({'status': 10001, 'message': 'Parameter Error'})

def add_release_model(request):
    """创建软件发行型号"""
    if request.method == "POST":
        name = request.POST.get('release_name', '')
        pid = request.POST.get('project_id', '')
        if name != '' and pid != '':
            project = models.Release_Project.objects.get(id=int(pid))
            models.Release_Model.objects.create(name=name, father=project)
            return my_response({'status': 10000, 'message': f'Project {name}'})
        elif name != '' and pid == '':
            models.Release_Model.objects.create(name=name)
            return my_response({'status': 10000, 'message': f'Project {name}'})
        else:
            return my_response({'status': 10001, 'message': 'Parameter Error'})

def api_upload_release(request):
    """上传软件"""
    if request.method == "POST":
        file_name = request.POST.get('name', '')
        file_notes = request.POST.get('notes', '')
        release_id = request.POST.get('rid', '')
        if release_id == '':
            return my_response({'status': 10001, 'message': 'Project Error'})
        file_data = request.FILES
        if len(file_data) > 0:
            file = file_data.get('avatar')
            if file_name != '':
                file_name += os.path.splitext(file.name)[1]
            else:
                file_name = file.name
            flag = handle_uploaded_file(file)
            if flag == 0:
                return my_response({'status': 10002, 'message': 'File Type Error'})
            release = models.Release_Model.objects.get(id=release_id)
            new = models.Release_Version.objects.create(
                father = release,
                name = file_name,
                notes = file_notes,
                uuid = flag
            )
            models.Release_File.objects.create(
                release_version_id = new.id,
                name = file.name,
                uuid = flag
            )
            release.version_count = release.version_count + 1
            release.save()
            return my_response({'status': 10000, 'message': 'Upload Success'})
        else:
            return my_response({'status': 10003, 'message': 'File Error'})

def handle_uploaded_file(file):
    """文件写入"""
    ext = file.name.split('.')[-1]
    if ext in ['html', 'htm', 'js', 'css', 'php']:
        return 0
    file_name = '{}.{}'.format(uuid.uuid4().hex[:10], ext)
 
    # file path relative to 'media' folder
    absolute_file_path = os.path.join('main/media', file_name)
 
    directory = os.path.dirname(absolute_file_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    with open(absolute_file_path, 'wb+') as destination:
        # Size, in bytes, The default is 64*2^10 bytes, or 64 KB
        for chunk in file.chunks():
            destination.write(chunk)

    return file_name

def api_download_release(request):
    """获取软件下载链接"""
    if request.method == "GET":
        id = request.GET.get('id', '')
        name = request.GET.get('name', '')
        if id != '':
            uuid = models.Release_File.objects.get(release_version_id=id).uuid
            if os.path.exists(f'main/media/{uuid}'):
                return my_response({'status': 10000, 'message': f'file/{name}&{uuid}'})
            else:
               return my_response({'status': 10002, 'message': f'File 404'}) 
        else:
            return my_response({'status': 10001, 'message': 'Parameter Error'})

def api_download_file(request, file_name, uuid):
    """下载文件"""
    if request.method == "GET":
        response = FileResponse(open(f'main/media/{uuid}', 'rb'))
        response['Content-Disposition']="attachment; filename=" + parse.quote(file_name, encoding="utf-8")
        return response

def api_delete_release(request):
    """删除发行以及文件"""
    if request.method == "GET":
        id = request.GET.get('id', '')
        if id != '':
            file = models.Release_File.objects.get(release_version_id=id)
            uuid = file.uuid
            version = models.Release_Version.objects.get(uuid=uuid)
            release = version.father
            absolute_file_path = os.path.join('main/media', uuid)  
            if os.path.exists(absolute_file_path):
                os.remove(absolute_file_path)
            else:
                return my_response({'status': 10001, 'message': 'File Null'})
            version.delete()
            file.delete()
            release.version_count -= 1
            release.save()
            return my_response({'status': 10000, 'message': 'Success'})
        else:
            return my_response({'status': 10001, 'message': 'File Null'})

def api_replace_release(request):
    """替换软件文件"""
    if request.method == "POST":
        id = request.POST.get('id', '')
        file_data = request.FILES
        uuid = models.Release_File.objects.get(release_version_id=id).uuid
        if len(file_data) > 0:
            file = file_data.get('avatar')
            replace_uploaded_file(file, uuid)
            return my_response({'status': 10000, 'message': 'Success'})
        else:
            return my_response({'status': 10003, 'message': 'File Null'})

def replace_uploaded_file(file, uuid):
    """替换文件实例"""
    # file path relative to 'media' folder
    absolute_file_path = os.path.join('main/media', uuid)
 
    directory = os.path.dirname(absolute_file_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    with open(absolute_file_path, 'wb+') as destination:
        for chunk in file.chunks(10*1024*1024):
            destination.write(chunk)

    return 1
