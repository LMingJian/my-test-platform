import csv
import json
import os
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render

from main import models

@login_required()  # 自动登录判断
def view_case(request):
    if 'make' in request.path:
        case_id = request.GET.get('cid', '')
        case = models.Case_Data.objects.get(id=case_id)
        content = {'case': case}
        return render(request, 'case-make.html', context=content)
    id = request.GET.get('id', '')
    page_id = request.GET.get('page', '1')
    user_id = request.GET.get('user', '')
    if id == '':
        project_list = models.Test_Project.objects.exclude(show_case=False).order_by('-create_time')
        return render(request, 'case-index.html', context={'project_list': project_list})
    project = models.Test_Project.objects.get(id=id)
    if user_id != '':
        user = User.objects.get(id=int(user_id))
        case = models.Case_Data.objects.filter(project=project).filter(creater=user).order_by('-order')
        all = 0
    else:
        case = models.Case_Data.objects.filter(project=project).order_by('-order')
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

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def api_get_case(request):
    """获取用例数据"""
    if request.method == "GET":
        case_id = request.GET.get('cid', '')
        if case_id != '':
            case = models.Case_Data.objects.get(id=case_id)
            if case.data:
                case_data = json.loads(case.data)
                return my_response({'status': 10000, 'message': case_data})
            else:
                return my_response({'status': 10000, 'message': ''})
        else:
            return my_response({'status': 10002, 'message': 'Error'})

def api_modify_case(request):
    """变更用例数据"""
    if request.method == "POST":
        case_id = request.POST.get('cid', '')
        case_name = request.POST.get('case_name', '')
        case_data = request.POST.get('case_data', '')
        case = models.Case_Data.objects.get(id=case_id)
        if case_name != '':
            case.name = case_name
        if case_data != '':
            case.data = case_data
        case.save()
        return my_response({'status': 10000, 'data': case.data, 'name': case.name})

def api_create_case(request):
    """创建用例"""
    if request.method == "POST":
        pid = request.POST.get('pid', '')
        uid = request.POST.get('uid', '')
        project = models.Test_Project.objects.get(id=pid)
        order = len(models.Case_Data.objects.filter(project=project)) + 1
        user = User.objects.get(id=int(uid))
        case = models.Case_Data.objects.create(project=project, creater=user, name='双击以变更名称', order=order)
        return my_response({'status': 10000, 'message': case.id})

def api_get_nextCase(request):
    """获取下一个用例"""
    if request.method == "GET":
        cid = request.GET.get('cid', '')
        pid = request.GET.get('pid', '')
        uid = request.GET.get('uid', '')
        if uid != '':
            creater = User.objects.get(id=int(uid))
            next = models.Case_Data.objects.filter(project_id=pid).filter(creater=creater)
        else:
            next = models.Case_Data.objects.filter(project_id=pid)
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
            creater = User.objects.get(id=int(uid))
            next = models.Case_Data.objects.filter(project_id=pid).filter(creater=creater)
        else:
            next = models.Case_Data.objects.filter(project_id=pid)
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
        case = models.Case_Data.objects.get(id=csae_id)
        if case_name != '':
            case.name = case_name
        if case_data != '':
            case.data = case_data
        case.save()
        # 新建
        uid = request.POST.get('uid', '')
        creater = User.objects.get(id=int(uid))
        project = case.project
        order = len(models.Case_Data.objects.filter(project=project)) + 1
        new_case = models.Case_Data.objects.create(project=project, creater=creater, name='双击以变更名称', order=order)
        # 返回
        return my_response({'status': 10000, 'message': new_case.id})

def api_modify_caseStatus(request):
    """变更用例状态"""
    if request.method == 'POST':
        status_id = request.POST.get('status_id', '')
        case_id = request.POST.get('case_id', '')
        case = models.Case_Data.objects.get(id=case_id)
        case.status = int(status_id)
        case.save()
        order = case.order + 1
        project = case.project
        next = models.Case_Data.objects.filter(project=project).filter(order=order)
        if next:
            return my_response({'status': 10000, 'message': next[0].id})
        else:
            return my_response({'status': 10000, 'message': 'None'})

def api_delete_case(request):
    """删除用例"""
    if request.method == 'DELETE':
        case_id = request.body.decode().replace('cid=', '')
        models.Case_Data.objects.get(id=case_id).delete()
        return my_response({'status': 10000, 'message': 'Success'})

def api_get_caseCount(request):
    """获取用例计数"""
    if request.method == 'GET':
        flag = request.GET.get('flag', '')
        if flag == '0':
            pid = request.GET.get('pid', '')
            project = models.Test_Project.objects.get(id=pid)
            bug = models.Case_Data.objects.filter(project=project)
            temp = {}
            temp[f'{project.id}'] = len(bug)
            return my_response({'status': 10000, 'message': temp})            
        elif flag == '1':
            project_list = models.Test_Project.objects.exclude(show_case=False)
            temp = {}
            for each in project_list:
                case = models.Case_Data.objects.filter(project=each)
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
            user = User.objects.get(id=int(uid))
            case = models.Case_Data.objects.filter(project_id=pid).filter(creater=user)
            export_filename = f'case_{pid}_{uid}.csv'
            case_path = os.path.join('main/media/case', export_filename)
            with open(case_path, 'w', newline='', encoding='UTF-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['序号', '作者', '名称', '数据'])
                for each in case:
                    if not each.data:
                        continue
                    final = []
                    final.append(f'{each.order}')
                    final.append(each.creater.username)
                    final.append(each.name)
                    final.append(each.data)
                    writer.writerow(final)
            return my_response({'status': 10000, 'message': f'media/case/{export_filename}'})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
