import copy
import csv
import json
import uuid
import os

from urllib import parse
import zipfile


from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from main import models

# Create your views here.
@login_required()
def view_setting(request):
    project = models.Project.objects.all()
    content = {
        'project': project,
    }
    return render(request, 'setting.html', content)

@login_required()
def view_case(request):
    id = request.GET.get('id', '')
    page_id = request.GET.get('page', '1')
    user_id = request.GET.get('user', '')
    if id == '':
        project_list = models.Project.objects.exclude(if_case=0).order_by('-create_time')
        return render(request, 'case-index.html', context={'project_list': project_list})
    project = models.Project.objects.get(id=id)
    if user_id != '':
        user_first_name = User.objects.get(id=user_id).first_name
        case = models.Case.objects.filter(project=project).filter(creater=user_first_name).order_by('-order')
        all = 0
    else:
        case = models.Case.objects.filter(project=project).order_by('-order')
        all = 1
    page = Paginator(case, 12)
    page_count = page.num_pages
    page_current = int(page_id)
    if page_current > page_count:
        page_current = 1
    content = {
        'project': project,
        'case': page.page(page_current),
        'page_count': range(page_count),
        'page_count_len': page_count,
        'page_current': page_current,
        'all': all,
    }
    return render(request, 'case.html', context=content)

@login_required()
def view_case_make(request):
    case_id = request.GET.get('cid', '')
    case = models.Case.objects.get(id=case_id)
    content = {
        'case': case,
    }
    return render(request, 'case-make.html', context=content)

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

def api_get_caseData(request):
    """获取用例数据"""
    if request.method == "GET":
        case_id = request.GET.get('cid', '')
        if case_id != '':
            case = models.Case.objects.get(id=case_id)
            if case.data:
                case_data = json.loads(case.data)
                return my_response({'status': 10000, 'message': case_data})
            else:
                return my_response({'status': 10000, 'message': ''})
        else:
            return my_response({'status': 10002, 'message': 'Error'})

def api_modify_caseData(request):
    """变更用例数据"""
    if request.method == "POST":
        case_id = request.POST.get('cid', '')
        case_name = request.POST.get('case_name', '')
        case_data = request.POST.get('case_data', '')
        case = models.Case.objects.get(id=case_id)
        if case_name != '':
            case.name = case_name
        if case_data != '':
            case.data = case_data
        case.save()
        return my_response({'status': 10000, 'data': case.data, 'name': case.name})

def api_create_caseData(request):
    """创建用例"""
    if request.method == "POST":
        pid = request.POST.get('pid', '')
        creater = request.POST.get('creater', '')
        uid = request.POST.get('uid', '')
        project = models.Project.objects.get(id=pid)
        order = len(models.Case.objects.filter(project=project)) + 1
        if creater != '':
            case = models.Case.objects.create(project=project, creater=creater, name='双击以变更名称', order=order)
        else:
            case = models.Case.objects.create(project=project, creater=uid, name='双击以变更名称', order=order)
        return my_response({'status': 10000, 'message': case.id})

def api_get_nextCase(request):
    """获取下一个用例"""
    if request.method == "GET":
        cid = request.GET.get('cid', '')
        pid = request.GET.get('pid', '')
        uid = request.GET.get('uid', '')
        if uid != '':
            creater_name = User.objects.get(id=uid).first_name
            next = models.Case.objects.filter(project_id=pid).filter(creater=creater_name)
        else:
            next = models.Case.objects.filter(project_id=pid)
        length = len(next)
        next_id = 0
        for each in next:
            if str(each.id) == cid:
                if next_id + 1 < length:
                    next_id = next[next_id+1].id
                    return my_response({'status': 10000, 'message': next_id})
                break
            next_id += 1
        return my_response({'status': 10000, 'message': 'None'})           

def api_get_backCase(request):
    """获取上一个用例"""
    if request.method == "GET":
        cid = request.GET.get('cid', '')
        pid = request.GET.get('pid', '')
        uid = request.GET.get('uid', '')
        if uid != '':
            creater_name = User.objects.get(id=uid).first_name
            next = models.Case.objects.filter(project_id=pid).filter(creater=creater_name)
        else:
            next = models.Case.objects.filter(project_id=pid)
        next_id = 0
        for each in next:
            if str(each.id) == cid:
                if next_id != 0:
                    next_id = next[next_id-1].id
                    return my_response({'status': 10000, 'message': next_id})
                break
            next_id += 1
        return my_response({'status': 10000, 'message': 'None'})     

def api_get_nextNewCase(request):
    """创建下一个新用例"""
    if request.method == "POST":
        # 保存数据
        csae_id = request.POST.get('cid', '')
        case_name = request.POST.get('case_name', '')
        case_data = request.POST.get('case_data', '')
        case = models.Case.objects.get(id=csae_id)
        if case_name != '':
            case.name = case_name
        if case_data != '':
            case.data = case_data
        case.save()
        # 新建
        creater = request.POST.get('creater', '')
        project = case.project
        order = len(models.Case.objects.filter(project=project)) + 1
        new_case = models.Case.objects.create(project=project, creater=creater, name='双击以变更名称', order=order)
        # 返回
        return my_response({'status': 10000, 'message': new_case.id})

def api_modify_caseStatus(request):
    """变更用例状态"""
    if request.method == 'POST':
        status_id = request.POST.get('status_id', '')
        case_id = request.POST.get('case_id', '')
        case = models.Case.objects.get(id=case_id)
        if status_id == '0':
            case.status = '通过'
            case.save()
        elif status_id == '1':
            case.status = '失败'
            case.save()
        elif status_id == '2':
            case.status = '阻塞'
            case.save()
        else:
            return my_response({'status': 10001, 'message': 'Unknow Flag'})
        order = case.order + 1
        project = case.project
        next = models.Case.objects.filter(project=project).filter(order=order)
        if next:
            return my_response({'status': 10000, 'message': next[0].id})
        else:
            return my_response({'status': 10000, 'message': 'None'})

def api_delete_case(request):
    """删除用例"""
    if request.method == 'DELETE':
        case_id = request.body.decode().replace('cid=', '')
        models.Case.objects.get(id=case_id).delete()
        return my_response({'status': 10000, 'message': 'Success'})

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

def api_get_caseCount(request):
    """获取用例计数"""
    if request.method == 'GET':
        flag = request.GET.get('flag', '')
        if flag == '0':
            pid = request.GET.get('pid', '')
            project = models.Project.objects.get(id=pid)
            bug = models.Case.objects.filter(project=project)
            temp = {}
            temp[f'{project.id}'] = len(bug)
            return my_response({'status': 10000, 'message': temp})            
        elif flag == '1':
            project_list = models.Project.objects.exclude(if_case=0)
            temp = {}
            for each in project_list:
                case = models.Case.objects.filter(project=each)
                temp[f'{each.id}'] = len(case)
            return my_response({'status': 10000, 'message': temp})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
        
def api_export_case(request):
    """导出用例"""
    if request.method == 'GET':
        uid = request.GET.get('uid', '')
        pid = request.GET.get('pid', '')
        if uid != '' and pid != '':
            user_name = User.objects.get(id=int(uid)).first_name
            case = models.Case.objects.filter(project_id=pid).filter(creater=user_name)
            export_filename = f'case_{pid}_{uid}.csv'
            case_path = os.path.join('main/media/case', export_filename)
            with open(case_path, 'w', newline='', encoding='UTF-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['序号', '作者', '名称', '标题/前置条件', '步骤', '预期结果'])
                for each in case:
                    if not each.data:
                        continue
                    case_data = json.loads(each.data)['data']
                    case_title = case_data['topic']
                    case_children = case_data['children']
                    reader = case_reader(case_children)
                    clean_data = case_clean(reader)
                    final = []
                    for cx in clean_data:
                        temp = []
                        temp.append(each.order)
                        temp.append(each.creater)
                        temp.append(each.name)
                        temp.append(case_title)
                        temp.append('->'.join(cx[:-1]))
                        temp.append(cx[-1])
                        final.append(temp)
                    for loop in final:
                        writer.writerow(loop)
            return my_response({'status': 10000, 'message': f'media/case/{export_filename}'})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
        
def case_reader(data: list):
    if len(data) > 1:
        result = []
        for each in data:
            temp = []
            temp.append(each['topic'])
            try:
                temp = temp + case_reader(each['children'])
            except BaseException:
                pass
            result.append(temp)
        return result
    else:
        temp = []
        temp.append(data[0]['topic'])
        try:
            temp = temp + case_reader(data[0]['children'])
        except BaseException:
            pass
        return temp
    
def case_clean(data: list):
    step = []
    copy_data = copy.deepcopy(data)
    for ax in data:
        if type(ax) == list:
            break
        step.append(copy_data.pop(0))
    result = []
    if copy_data:
        for bx in copy_data:
            result.append(step + bx)
    else:
        result.append(step)
    temp = []
    end = []
    for cx in result:
        if check_list(cx):
            temp = temp + case_clean(cx)
        else:
            end.append(cx)
    return end + temp

def check_list(data: list):
    """判断列表里面是否还包含列表元素"""
    for each in data:
        if type(each) == list:
            return 1
    return 0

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
