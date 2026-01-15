from django.urls import path, re_path
from django.views.static import serve
from TestPlatform.settings import MEDIA_ROOT, STATIC_ROOT
from main import viewsBug, viewsIndex, viewsRelease, viewsCase, viewsSetting, viewsVersion, viewsFeedback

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
    
    # 用例管理页
    path('case', viewsCase.view_case, name='case'),
    path('case/make', viewsCase.view_case),

    # 用例页接口
    path('api/create_case', viewsCase.api_create_case),
    path('api/get_case_data', viewsCase.api_get_case),
    path('api/get_case_count', viewsCase.api_get_caseCount),
    path('api/get_next_case', viewsCase.api_get_nextCase),
    path('api/get_back_case', viewsCase.api_get_backCase),
    path('api/get_next_newCase', viewsCase.api_get_nextNewCase),
    path('api/modify_case_data', viewsCase.api_modify_case),
    path('api/modify_case_status', viewsCase.api_modify_caseStatus),
    path('api/delete_case', viewsCase.api_delete_case),
    path('api/export_case', viewsCase.api_export_case),

    # 版本管理页
    path('version', viewsVersion.view_version, name='version'),

    # 版本管理接口
    path('api/get_version_count', viewsVersion.api_get_versionCount),
    path('api/get_version_data', viewsVersion.get_version_data),
    path('api/modify_version_data', viewsVersion.api_modify_versionData),
    path('api/modify_version_status', viewsVersion.api_modify_versionStatus),

    # 系统设置页
    path('setting', viewsSetting.view_setting, name='setting'),

    # 系统设置接口
    path('api/create_user', viewsSetting.api_create_user),
    path('api/get_project_status', viewsSetting.api_get_projectStatus),
    path('api/modify_project_status', viewsSetting.api_modify_projectStatus),
    path('api/delete_session', viewsSetting.api_delete_session),
    
    # 其他接口
    path('api/upload_report', viewsSetting.api_upload_report),

    # 静态资源   
    re_path(r'media/(?P<path>.*)$', serve, {'document_root': MEDIA_ROOT}),
    re_path(r'static/(?P<path>.*)$', serve, {'document_root': STATIC_ROOT}),

    # 反馈管理页
    path('feedback', viewsFeedback.view_feedback, name='feedback'),

    # 反馈管理接口
    path('api/add_feedback', viewsFeedback.api_add_feedback),
    path('api/add_feedback_chat', viewsFeedback.api_add_feedbackChat),
    path('api/upload_feedback', viewsFeedback.api_upload_feedback),
    path('api/get_feedback_chat', viewsFeedback.api_get_feedbackChat),
    path('api/get_feedback_file', viewsFeedback.api_get_feedbackFile),
    path('api/get_feedback_count', viewsFeedback.api_get_feedbackCount),
    path('api/change_feedback_status', viewsFeedback.api_change_feedbackStatus),

]