from django.urls import path, re_path
from django.views.static import serve
from TestPlatform.settings import MEDIA_ROOT, STATIC_ROOT
from main import views, viewsBug, viewsIndex, viewsRelease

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
    path('bug', viewsBug.view_bug, name='bug'),

    # 缺陷页接口
    path('api/bug_count', viewsBug.api_bug_count),
    path('api/create_test_project', viewsBug.api_create_test_project),
    path('api/create_node', viewsBug.api_create_node),
    path('api/create_bug', viewsBug.api_create_bug),
    path('api/create_version', viewsBug.api_create_version),
    path('api/create_tag', viewsBug.api_create_tag),
    path('api/get_node', viewsBug.api_get_node),
    path('api/get_bug', viewsBug.api_get_bug),
    path('api/get_version', viewsBug.api_get_version),
    path('api/get_tag', viewsBug.api_get_tag),
    path('api/modify_bug', viewsBug.api_modify_bug),
    path('api/modify_node', viewsBug.api_modify_node),
    path('api/delete_node', viewsBug.api_delete_node),
    path('api/export_bug', viewsBug.api_export_bug),
    
    # 用例页
    path('setting', views.view_setting, name='setting'),
    path('case', views.view_case, name='case'),
    path('case_make', views.view_case_make, name='case_make'),
    path('version', views.view_version, name='version'),


    path('api/upload_report', views.api_upload_report),
  
    path('api/create_user', views.api_create_user),
    path('api/create_case', views.api_create_caseData),

    # 获取接口

    path('api/get_case_data', views.api_get_caseData),
    path('api/get_case_count', views.api_get_caseCount),
    path('api/get_next_case', views.api_get_nextCase),
    path('api/get_back_case', views.api_get_backCase),
    path('api/get_next_newCase', views.api_get_nextNewCase),
    path('api/get_project_status', views.api_get_projectStatus),
    path('api/get_version_count', views.api_get_versionCount),
    path('api/get_version_data', views.get_version_data),
    
    # 修改接口

    path('api/modify_case_data', views.api_modify_caseData),
    path('api/modify_case_status', views.api_modify_caseStatus),
    path('api/modify_project_status', views.api_modify_projectStatus),
    
    path('api/modify_version_data', views.api_modify_versionData),
    path('api/modify_version_status', views.api_modify_versionStatus),

    # 删除接口 

    path('api/delete_case', views.api_delete_case),
    path('api/delete_session', views.api_delete_session),

    # 导出接口
    path('api/export_case', views.api_export_case),

    # 静态资源   
    re_path(r'media/(?P<path>.*)$', serve, {'document_root': MEDIA_ROOT}),
    re_path(r'static/(?P<path>.*)$', serve, {'document_root': STATIC_ROOT}),
]