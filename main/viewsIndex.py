from django.http import JsonResponse
from django.contrib import auth
from django.middleware.csrf import rotate_token
from django.shortcuts import render
from main import models

# Create your views here.

def view_login(request):
    rotate_token(request)  # 随机设置 csrf token
    return render(request, 'login.html')

def view_index(request):
    project = models.Test_Project.objects.exclude(show_bug=False)
    report = models.Test_Report.objects.all().order_by('-id')
    content = {
        'project': project,
        'report': report,
    }
    return render(request, 'index.html', content)

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def api_login(request):
    """登录"""
    if request.method == 'POST':
        name = request.POST.get('name', '')
        password = request.POST.get('password', '')
        user = auth.authenticate(username=name, password=password)
        if user:
            auth.login(request, user)
            return my_response({'status': 10000, 'message': 'Login Success'})
        else:
            return my_response({'status': 10001, 'message': 'Login Fail'})

def api_logout(request):
    """注销"""
    auth.logout(request)
    return my_response({'status': 10000, 'message': 'Logout Success'})


def api_get_bugStatistics(request):
    """获取统计项目以及数据"""
    if request.method == "GET":
        flag = request.GET.get('flag', '')
        if flag == '1':
            # 默认统计全部项目
            option = statistics_default()
            return my_response({'status': 10000, 'message': option})
        elif flag == '2':
            # 按类型统计
            pid = request.GET.get('pid', '')
            option = statistics_type(pid)
            return my_response({'status': 10000, 'message': option})
        elif flag == '3':
            # 按时间统计
            pid = request.GET.get('pid', '')
            option = statistics_time(pid)
            return my_response({'status': 10000, 'message': option})
        else:
            return my_response({'status': 10003, 'message': 'Unknow Flag'})


def statistics_default():
    """统计全部项目"""
    projects = models.Test_Project.objects.exclude(show_bug=False)
    project_list = []; total_list = []
    open_list = []; close_list = []; revoke_list = []
    for each in projects:
        project_list.append(each.name)
        bug = models.Bug_Data.objects.filter(project=each)
        total = len(bug)
        total_list.append(total)
        bug_open = 0 ; bug_close = 0 ; bug_revoke = 0
        for data in bug:
            status = data.status.status
            if status in ['建议', '警告', '严重', '仍有问题']:
                bug_open += 1
            elif status in ['已改', '已改并关闭']:
                bug_close += 1
            elif status in ['不改', '不改并关闭', '搁置']:
                bug_revoke += 1
        open_list.append(bug_open)
        close_list.append(bug_close)
        revoke_list.append(bug_revoke)
    option = {
        'title': {
            'text': '项目 BUG 总数'
        },
        'tooltip': {
            'trigger': 'axis',
            'axisPointer': {
                'type': 'shadow'
            }
        },
        'legend': {
            'data': [
                {'name': 'BUG 数', 'itemStyle': {'color': 'rgb(84, 112, 198)'}},
                {'name': '已处理', 'itemStyle': {'color': 'rgb(145, 204, 117)'}},
                {'name': '待处理', 'itemStyle': {'color': 'rgb(238, 102, 102)'}},
                {'name': '撤销', 'itemStyle': {'color': '#6c757d'}},
            ]
        },
        'xAxis': {
            'data': project_list
        },
        'yAxis': {
            'type': 'value'
        },
        'dataZoom': [
            {
                'show': 'true',
                'start': '0',
                'end': '100',
            },
            {
                'type': 'inside',
                'start': '0',
                'end': '100',
            },
        ],
        'series': [
            {
                'name': 'BUG 数',
                'type': 'bar',
                'label': {'show': 'true', 'position': 'top', 'fontSize': 20},
                'itemStyle': {'color': 'rgb(84, 112, 198)'},
                'data': total_list,
            },
            {
                'name': '撤销',
                'type': 'bar',
                'stack': 'Bug',
                'itemStyle': {'color': '#6c757d'},
                'data': revoke_list,
            },
            {
                'name': '已处理',
                'type': 'bar',
                'stack': 'Bug',
                'itemStyle': {'color': 'rgb(145, 204, 117)'},
                'data': close_list,
            },
            {
                'name': '待处理',
                'type': 'bar',
                'stack': 'Bug',
                'itemStyle': {'color': 'rgb(238, 102, 102)'},
                'data': open_list,
            },
        ],
    }
    return option

def statistics_type(pid):
    """类型统计"""
    bug_type = []; type_list = {}
    project_name = ''
    for each in models.Bug_Type.objects.all():
        bug_type.append(each.name)
    # 统计
    project = models.Test_Project.objects.get(id=pid)
    project_name = project.name
    bug = models.Bug_Data.objects.filter(project=project)
    for each in bug:
        type = each.type.name
        if type not in type_list.keys():
            type_list[type] = 1
        else:
            type_list[type] += 1
    for k in bug_type:
        if k not in type_list.keys():
            type_list[k] = 0

    # option
    result = []
    for key, value in type_list.items():
        result.append({'name': key, 'value': value})
    option = {
        'title': {
            'text': project_name,
            'left': 'center'
        },
        'tooltip': {
            'trigger': 'item'
        },
        'legend': {
            'orient': 'horizontal',
            'bottom': 'bottom'
        },
        'series': [
            {
                'name': project_name,
                'type': 'pie',
                'radius': '60%',
                'data': result,
                'emphasis': {
                    'itemStyle': {
                        'shadowBlur': 10,
                        'shadowOffsetX': 0,
                        'shadowColor': 'rgba(0, 0, 0, 0.5)'
                    }
                }
            }
        ]
    }
    return option

def statistics_time(pid):
    """时间统计"""
    type_list = {}; bug_type = []
    project_name = ''
    for each in models.Bug_Type.objects.all():
        bug_type.append(each.name)
    # 统计
    project = models.Test_Project.objects.get(id=pid)
    project_name = project.name
    bug = models.Bug_Data.objects.filter(project=project)
    for each in bug:
        type = each.type.name
        time = each.create_time.strftime('%Y')
        if time not in type_list.keys():
            temp = {'BUG 数': 1}
            type_list[time] = temp
        else:
            type_list[time]['BUG 数'] += 1
        #-------------------------
        if type not in type_list[time].keys():
            type_list[time][type] = 1
        else:
            type_list[time][type] += 1
    #----------------------------
    for k in bug_type:
        for e in type_list.values():
            if k not in e:
                e[k] = 0

    # option
    key_result = []
    value_result = {}
    for key, value in type_list.items():
        key_result.append(key)
        for k, v in value.items():
            if k not in value_result.keys():
                value_result[k] = [v]
            else:
                value_result[k].append(v)
    key_result.reverse()
    for e in value_result.values():
        e.reverse()
    end = []
    for k, v in value_result.items():
        if k == 'BUG 数':
            end.append({
                'name': 'BUG 数',
                'type': 'bar',
                'label': {'show': 'true', 'position': 'top', 'fontSize': 20},
                'data': v,
            })
        else:
            end.append({
            'name': k,
            'type': 'bar',
            'stack': 'Bug',
            'data': v,
            })
    option = {
        'title': {
            'text': project_name
        },
        'tooltip': {
            'trigger': 'axis',
            'axisPointer': {
                'type': 'shadow'
            }
        },
        'legend': {
            'data': [
                {'name': 'BUG 数', 'itemStyle': {'color': 'rgb(84, 112, 198)'}}
            ]
        },
        'xAxis': {
            'data': key_result
        },
        'yAxis': {
            'type': 'value'
        },
        'dataZoom': [
            {
                'show': 'true',
                'start': '0',
                'end': '100',
            },
            {
                'type': 'inside',
                'start': '0',
                'end': '100',
            },
        ],
        'series': end,
    }
    return option
