import csv
import os
from django.utils import timezone
from django.http import JsonResponse
from django.shortcuts import render
from main import models

def view_bug(request):
    id = request.GET.get('id', '')
    if id == '':
        project_list = models.Test_Project.objects.exclude(show_bug=False).order_by('-create_time')
        return render(request, 'bug-index.html', context={'project_list': project_list})
    # 预留后门，查看所有提交的BUG记录
    all = request.GET.get('all', '')
    if all != '':
        all = 1
    # 获取项目架构
    project = models.Test_Project.objects.get(id=id)
    h1 = models.Test_Project_Structure_Node_H1.objects.filter(father=project).order_by('number')
    node_tree = {}
    for a in h1:
        h2h3 = {}
        h2 = models.Test_Project_Structure_Node_H2.objects.filter(father=a).order_by('number')
        for b in h2:
            h3h4 = {}
            h3 = models.Test_Project_Structure_Node_H3.objects.filter(father=b).order_by('number')
            for c in h3:
                h4h5 = {}
                h4 = models.Test_Project_Structure_Node_H4.objects.filter(father=c).order_by('number')
                for d in h4:
                    h5 = models.Test_Project_Structure_Node_H5.objects.filter(father=d).order_by('number')
                    h4h5[d] = h5
                h3h4[c] = h4h5
            h2h3[b] = h3h4
        node_tree[a] = h2h3
    # -----------
    project_bug = models.Bug_Data.objects.filter(project=project)
    h1_bug = project_bug.filter(h2=None).filter(h3=None).filter(h4=None).filter(h5=None).order_by('-id')
    h2_bug = project_bug.filter(h1=None).filter(h3=None).filter(h4=None).filter(h5=None).order_by('-id')
    h3_bug = project_bug.filter(h1=None).filter(h2=None).filter(h4=None).filter(h5=None).order_by('-id')
    h4_bug = project_bug.filter(h1=None).filter(h2=None).filter(h3=None).filter(h5=None).order_by('-id')
    h5_bug = project_bug.filter(h1=None).filter(h2=None).filter(h3=None).filter(h4=None).order_by('-id')
    status = models.Bug_Status.objects.all()
    tag = models.Bug_Tag.objects.all()
    type = models.Bug_Type.objects.all()
    version = models.Test_Project_Version.objects.filter(father=project).exclude(status=False).order_by('-id')[:10]
    content = {
        'project': project,
        'node_tree': node_tree,
        'h1': h1,
        'h1_bug': h1_bug,
        'h2_bug': h2_bug,
        'h3_bug': h3_bug,
        'h4_bug': h4_bug,
        'h5_bug': h5_bug,
        'status': status,
        'type': type,
        'tag': tag,
        'all': all,
        'version': version,
    }
    return render(request, 'bug.html', context=content)

#--------------接口---------------------------------------#

def my_response(data):
    """响应"""
    response = JsonResponse(data)
    response['Content-Type'] = 'application/json; charset=UTF-8'
    return response

def api_bug_count(request):
    """获取 BUG 计数"""
    if request.method == 'GET':
        all = request.GET.get('all', '')
        if all == '0':
            pid = request.GET.get('pid', '')
            project = models.Test_Project.objects.get(id=pid)
            bug = models.Bug_Data.objects.filter(project=project).exclude(status__name='已改并关闭').exclude(status__name='不改并关闭').exclude(status__name='搁置')
            temp = {}
            temp[f'{project.id}'] = len(bug)
            return my_response({'status': 10000, 'message': temp})            
        elif all == '1':
            project_list = models.Test_Project.objects.exclude(show_bug=False)
            temp = {}
            for each in project_list:
                bug = models.Bug_Data.objects.filter(project=each).exclude(status__name='已改并关闭').exclude(status__name='不改并关闭').exclude(status__name='搁置')
                temp[f'{each.id}'] = len(bug)
            return my_response({'status': 10000, 'message': temp})
        else:
            return my_response({'status': 10001, 'message': 'Error'})

def api_create_test_project(request):
    """创建测试项目"""
    if request.method == 'POST':
        name = request.POST.get('project_name', '')
        if name != '':
            models.Test_Project.objects.create(name=name)
            return my_response({'status': 10000, 'message': 'Success'})
        else:
            return my_response({'status': 10001, 'message': 'Fail'})

def api_create_bug(request):
    """添加BUG"""
    if request.method == 'POST':
        project_id = request.POST.get('project_id', '')
        node_flag = request.POST.get('node_flag', '')
        node_id = request.POST.get('node_id', '')
        name = request.POST.get('name', '')
        tester = request.POST.get('tester', '')
        status_id = request.POST.get('status_id', '')
        type_id = request.POST.get('type_id', '')
        tag_id = request.POST.get('tag_id', '')
        notes = request.POST.get('notes', '')
        vid = request.POST.get('vid', '')
            
        version = models.Test_Project_Version.objects.get(id=vid) if vid != '' else ''
        project = models.Test_Project.objects.get(id=project_id)
        status = models.Bug_Status.objects.get(id=status_id)
        type = models.Bug_Type.objects.get(id=type_id)
        tag = []
        for each in tag_id.split(','):
            if each != '':
                tag.append(models.Bug_Tag.objects.get(id=each))
        if node_flag == 'h1':
            node = models.Test_Project_Structure_Node_H1.objects.get(id=node_id)
            node.bug_count += 1
            node.save()
            bug = models.Bug_Data.objects.create(project=project, h1=node, name=name, tester=tester, status=status, type=type)
            bug.tag.set(tag)
            if version != '':
                bug.project_version = version
            bug.save()
        elif node_flag == 'h2':
            node = models.Test_Project_Structure_Node_H2.objects.get(id=node_id)
            node.bug_count += 1
            node.save()
            bug = models.Bug_Data.objects.create(project=project, h2=node, name=name, tester=tester, status=status, type=type)
            bug.tag.set(tag)
            if version != '':
                bug.project_version = version
            bug.save()
        elif node_flag == 'h3':
            node = models.Test_Project_Structure_Node_H3.objects.get(id=node_id)
            node.bug_count += 1
            node.save()
            bug = models.Bug_Data.objects.create(project=project, h3=node, name=name, tester=tester, status=status, type=type)
            bug.tag.set(tag)
            if version != '':
                bug.project_version = version
            bug.save()
        elif node_flag == 'h4':
            node = models.Test_Project_Structure_Node_H4.objects.get(id=node_id)
            node.bug_count += 1
            node.save()
            bug = models.Bug_Data.objects.create(project=project, h4=node, name=name, tester=tester, status=status, type=type)
            bug.tag.set(tag)
            if version != '':
                bug.project_version = version
            bug.save()
        elif node_flag == 'h5':
            node = models.Test_Project_Structure_Node_H5.objects.get(id=node_id)
            node.bug_count += 1
            node.save()
            bug = models.Bug_Data.objects.create(project=project, h4=node, name=name, tester=tester, status=status, type=type)
            bug.tag.set(tag)
            if version != '':
                bug.project_version = version
            bug.save()
        else:
            return my_response({'status': 10001, 'message': 'Node Error'})
        models.Bug_Note.objects.create(bug=bug, content=notes, user=tester)
        return my_response({'status': 10000, 'message': 'Success'})

def api_modify_bug(request):
    """变更BUG状态"""
    if request.method == 'POST':
        bug_id = request.POST.get('bug_id', '')
        status_id = request.POST.get('status_id', '')
        tag_id = request.POST.get('tag_id', '')
        bug_name = request.POST.get('bug_name', '')
        bug_note = request.POST.get('bug_note', '')
        bug_user = request.POST.get('bug_user', '')
        version_id = request.POST.get('version_id', '')
        type_id = request.POST.get('type_id', '')
        if bug_id == '':
            return my_response({'status': 10001, 'message': 'Parameter Error'})
        bug = models.Bug_Data.objects.get(id=bug_id)
        if status_id != '':
            status = models.Bug_Status.objects.get(id=status_id)
            bug.status = status
            bug.save()
        if tag_id != '':
            tag = models.Bug_Tag.objects.get(id=tag_id)
            bug.tag.add(tag)
            bug.save()
        if bug_note != '':
            bug_chat = models.Bug_Note.objects.get(bug_id=bug_id)
            bug_chat.content = bug_note
            bug_chat.user = bug_chat.user + ',' + bug_user
            bug_chat.save()
        if bug_name != '':
            bug.name = bug_name
            bug.save()
        if version_id != '':
            version = models.Test_Project_Version.objects.get(id=version_id)
            bug.project_version = version
            bug.save()
        if type_id != '':
            type = models.Bug_Type.objects.get(id=type_id)
            bug.type = type
            bug.save()
        return my_response({'status': 10000, 'message': 'Success'})

def api_get_bug(request):
    """获取BUG内容"""
    if request.method == 'GET':
        bug_id = request.GET.get('bug_id', '')
        if bug_id == '':
            return my_response({'status': 10001, 'message': 'Parameter Error'})
        bug = models.Bug_Data.objects.get(id=bug_id)
        node_data = None
        if bug.h1:
            node_data = {'node': 'h1', 'id': bug.h1.id}
        elif bug.h2:
            node_data = {'node': 'h2', 'id': bug.h2.id}
        elif bug.h3:
            node_data = {'node': 'h3', 'id': bug.h3.id}
        elif bug.h4:
            node_data = {'node': 'h4', 'id': bug.h4.id}
        elif bug.h5:
            node_data = {'node': 'h5', 'id': bug.h5.id}
        bug_note = models.Bug_Note.objects.get(bug_id=bug_id)
        content = bug_note.content
        bug_name = bug.name
        return my_response({'status': 10000, 'message': 'Success', 'name': bug_name, 'content': content, 'node': node_data})

def api_export_bug(request):
    if request.method == 'GET':
        pid = request.GET.get('pid', '')
        if pid != '':
            bug = models.Bug_Data.objects.filter(project_id=pid)
            export_filename = f'bug_{pid}.csv'
            case_path = os.path.join('main/media/case', export_filename)
            with open(case_path, 'w', newline='', encoding='UTF-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['序号','测试需求', '缺陷类型', '缺陷描述', '缺陷状态', '发现版本', '发现时间'])
                for each in bug:
                    requirement = ''
                    if each.h1:
                        h1 = each.h1
                        requirement = h1.name
                    elif each.h2:
                        h2 = each.h2
                        h1 = each.h2.father
                        requirement = f'{h1.name}/{h2.name}'
                    elif each.h3:
                        h3 = each.h3
                        h2 = h3.father
                        h1 = h2.father
                        requirement = f'{h1.name}/{h2.name}/{h3.name}'
                    elif each.h4:
                        h4 = each.h4
                        h3 = h4.father
                        h2 = h3.father
                        h1 = h2.father
                        requirement = f'{h1.name}/{h2.name}/{h3.name}/{h4.name}'
                    elif each.h5:
                        h5 = each.h5
                        h4 = h5.father
                        h3 = h4.father
                        h2 = h3.father
                        h1 = h2.father
                        requirement = f'{h1.name}/{h2.name}/{h3.name}/{h4.name}/{h5.name}'
                    create_time = timezone.localtime(each.create_time).strftime(f"%Y-%m-%d %H:%M:%S")
                    writer.writerow([each.id, requirement, each.type, each.name, each.status, each.project_version, create_time])
            return my_response({'status': 10000, 'message': f'media/case/{export_filename}'})
        else:
            return my_response({'status': 10001, 'message': 'Error'})
    
def api_get_node(request):
    """获取BUG节点"""
    if request.method == "GET":
        father = request.GET.get('father_id', '')
        querynode = request.GET.get('querynode', '')
        result = {}
        if father:
            if querynode == 'h1':
                h = models.Test_Project_Structure_Node_H1.objects.filter(father_id=father).order_by('number')
            elif querynode == 'h2':
                h = models.Test_Project_Structure_Node_H2.objects.filter(father_id=father).order_by('number')
            elif querynode == 'h3':
                h = models.Test_Project_Structure_Node_H3.objects.filter(father_id=father).order_by('number')
            elif querynode == 'h4':
                h = models.Test_Project_Structure_Node_H4.objects.filter(father_id=father).order_by('number')
            elif querynode == 'h5':
                h = models.Test_Project_Structure_Node_H5.objects.filter(father_id=father).order_by('number')
            else:
                return my_response({'status': 10001, 'message': 'Query Node Error'})
            for each in h:
                result[f'a{each.id}'] = each.name
            return my_response({'status': 10000, 'message': result})
        else:
            return my_response({'status': 10001, 'message': 'Father Node Error'})

def api_create_node(request):
    """添加节点"""
    if request.method == 'POST':
        node = request.POST.get('node', '')
        father = request.POST.get('father', '')
        name = request.POST.get('name', '')
        number = request.POST.get('number', '')
        if node == 'h1':
            fa = models.Test_Project.objects.get(id=father)
            models.Test_Project_Structure_Node_H1.objects.create(father=fa, name=name, number=number)
            return my_response({'status': 10000, 'message': 'Success'})
        elif node == 'h2':
            fa = models.Test_Project_Structure_Node_H1.objects.get(id=father)
            models.Test_Project_Structure_Node_H2.objects.create(father=fa, name=name, number=number)
            return my_response({'status': 10000, 'message': 'Success'})
        elif node == 'h3':
            fa = models.Test_Project_Structure_Node_H2.objects.get(id=father)
            models.Test_Project_Structure_Node_H3.objects.create(father=fa, name=name, number=number)
            return my_response({'status': 10000, 'message': 'Success'})
        elif node == 'h4':
            fa = models.Test_Project_Structure_Node_H3.objects.get(id=father)
            models.Test_Project_Structure_Node_H4.objects.create(father=fa, name=name, number=number)
            return my_response({'status': 10000, 'message': 'Success'})
        elif node == 'h5':
            fa = models.Test_Project_Structure_Node_H4.objects.get(id=father)
            models.Test_Project_Structure_Node_H5.objects.create(father=fa, name=name, number=number)
            return my_response({'status': 10000, 'message': 'Success'})
        else:
            return my_response({'status': 10001, 'message': 'Node Error'})

def api_modify_node(request):
    """修改节点"""
    if request.method == 'POST':
        new_name = request.POST.get('name', '')
        new_number = request.POST.get('number', '')
        node_id = request.POST.get('node_id', '')
        node_type = request.POST.get('node_type', '')
        if node_type == '#h1':
            node = models.Test_Project_Structure_Node_H1.objects.get(id=node_id)
        elif node_type == '#h2':
            node = models.Test_Project_Structure_Node_H2.objects.get(id=node_id)
        elif node_type == '#h3':
            node = models.Test_Project_Structure_Node_H3.objects.get(id=node_id)
        elif node_type == '#h4':
            node = models.Test_Project_Structure_Node_H4.objects.get(id=node_id)
        elif node_type == '#h5':
            node = models.Test_Project_Structure_Node_H5.objects.get(id=node_id)
        else:
            return my_response({'status': 10001, 'message': 'Unknow Flag'})
        node.number = new_number
        node.name = new_name
        node.save()
        return my_response({'status': 10000, 'message': 'Success'})

def api_delete_node(request):
    """删除节点"""
    if request.method == 'POST':
        node_id = request.POST.get('node_id', '')
        node_type = request.POST.get('node_type', '')
        if node_type == '#h1':
            models.Test_Project_Structure_Node_H1.objects.get(id=node_id).delete()
        elif node_type == '#h2':
            models.Test_Project_Structure_Node_H2.objects.get(id=node_id).delete()
        elif node_type == '#h3':
            models.Test_Project_Structure_Node_H3.objects.get(id=node_id).delete()
        elif node_type == '#h4':
            models.Test_Project_Structure_Node_H4.objects.get(id=node_id).delete()
        elif node_type == '#h5':
            models.Test_Project_Structure_Node_H5.objects.get(id=node_id).delete()
        else:
            return my_response({'status': 10001, 'message': 'Unknow Flag'})
        return my_response({'status': 10000, 'message': 'Success'})

def api_create_version(request):
    """创建版本"""
    if request.method == 'POST':
        fid = request.POST.get('fid', '')
        name = request.POST.get('name', '')
        note = request.POST.get('note', '')
        if name != '':
            project = models.Test_Project.objects.get(id=fid)
            version = models.Test_Project_Version.objects.create(father=project, name=name, note=note)
            """flag = version.id - 6
            if flag > 0:
                stop = models.Version.objects.get(id=flag)
                stop.status = '终止'
                stop.save()"""
            return my_response({'status': 10000, 'message': f'Success {version.name}'})
        else:
            return my_response({'status': 10001, 'message': 'Fail'})

def api_get_version(request):
    """获取版本"""
    if request.method == 'GET':
        fid = request.GET.get('fid', '')
        project = models.Test_Project.objects.get(id=fid)
        version = models.Test_Project_Version.objects.filter(father=project).exclude(status=False).order_by('-id')[:10]
        data = {}
        for each in version:
            data[f'a{each.id}'] = each.name
        return my_response({'status': 10000, 'message': data})
    
def api_get_tag(request):
    """获取标签"""
    if request.method == 'GET':
        tag = models.Bug_Tag.objects.all()
        data = {}
        for each in tag:
            data[f'a{each.id}'] = each.name
        return my_response({'status': 10000, 'message': data})

def api_create_tag(request):
    """创建标签"""
    if request.method == 'POST':
        tag = request.POST.get('tag_name', '')
        models.Bug_Tag.objects.create(name=tag)
        return my_response({'status': 10000, 'message': 'Success'})
