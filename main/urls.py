from django.urls import path, re_path
from django.views.static import serve
from TestPlatform.settings import MEDIA_ROOT, STATIC_ROOT
from main import views, viewsIndex, viewsRelease

urlpatterns = [
    # 首页与登录页
    path('', viewsIndex.view_index, name='index'),
    path('login', viewsIndex.view_login, name='login'),

    # 登录接口
    path('api/login', viewsIndex.api_login),
    path('api/logout', viewsIndex.api_logout),

    # Index 页接口
    path('api/get_bug_statistics', viewsIndex.api_get_bugStatistics),

    # 发行管理页
    path('release', viewsRelease.view_release, name='release'),

    # 发行页接口
    path('api/add_release_project', viewsRelease.add_release_project),
    path('api/add_release_model', viewsRelease.add_release_model),
    path('api/upload_release', viewsRelease.api_upload_release),
    path('api/download_release', viewsRelease.api_download_release),
    re_path(r'file/(?P<file_name>.+)&(?P<uuid>.+)$', viewsRelease.api_download_file),
    path('api/delete_release', viewsRelease.api_delete_release),
    path('api/replace_release', viewsRelease.api_replace_release),

    # 缺陷管理页
    path('workspace', views.view_workspace, name='workspace'),
    path('setting', views.view_setting, name='setting'),
    path('case', views.view_case, name='case'),
    path('case_make', views.view_case_make, name='case_make'),
    path('version', views.view_version, name='version'),


    path('api/upload_report', views.api_upload_report),

    path('api/create_workspace_project', views.api_create_workspaceProject),
    path('api/create_user', views.api_create_user),
    path('api/create_tag', views.api_create_tag),
    path('api/create_version', views.api_create_version),
    path('api/create_node', views.api_create_node),
    path('api/create_bug', views.api_create_bug),
    path('api/create_case', views.api_create_caseData),

    # 获取接口
    path('api/get_node', views.api_get_node),
    path('api/get_bug_data', views.api_get_bugData),
    path('api/get_bug_father', views.api_get_bugFather),
    path('api/get_version', views.api_get_version),
    path('api/get_bug_count', views.api_get_bugCount),
    path('api/get_case_data', views.api_get_caseData),
    path('api/get_case_count', views.api_get_caseCount),
    path('api/get_next_case', views.api_get_nextCase),
    path('api/get_back_case', views.api_get_backCase),
    path('api/get_next_newCase', views.api_get_nextNewCase),
    path('api/get_project_status', views.api_get_projectStatus),
    path('api/get_version_count', views.api_get_versionCount),
    path('api/get_version_data', views.get_version_data),
    
    # 修改接口
    path('api/modify_bug_status', views.api_modify_bugStatus),
    path('api/modify_bug_tag', views.api_modify_bugTag),
    path('api/modify_bug_data', views.api_modify_bugData),
    path('api/modify_bug_version', views.api_modify_bugVersion),
    path('api/modify_bug_type', views.api_modify_bugType),
    path('api/modify_case_data', views.api_modify_caseData),
    path('api/modify_case_status', views.api_modify_caseStatus),
    path('api/modify_project_status', views.api_modify_projectStatus),
    path('api/modify_node', views.api_modify_node),
    path('api/modify_version_data', views.api_modify_versionData),
    path('api/modify_version_status', views.api_modify_versionStatus),

    # 删除接口 
    path('api/delete_node', views.api_delete_node),
    path('api/delete_case', views.api_delete_case),
    path('api/delete_session', views.api_delete_session),

    # 导出接口
    path('api/export_bug', views.api_export_bug),
    path('api/export_case', views.api_export_case),

    # 静态资源   
    re_path(r'media/(?P<path>.*)$', serve, {'document_root': MEDIA_ROOT}),
    re_path(r'static/(?P<path>.*)$', serve, {'document_root': STATIC_ROOT}),
]