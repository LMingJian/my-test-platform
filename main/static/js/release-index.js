$(document).ready(function() {

    var toast = new bootstrap.Toast($(".toast"));
    var modal_release = new bootstrap.Modal(document.getElementById('release-add'));
    var modal_project = new bootstrap.Modal(document.getElementById('project-add'));
    const csrftoken = getCookie('csrftoken');

    // Modal 隐藏后清理输入
    $('.modal').on('hidden.bs.modal', function(){
        $("input").val('');
        $('select').val('');
    })

    // 创建产品
    $("body").on('click', '#release-add .modal-footer .btn-primary', ()=>{
        var release_name = $('#release-name').val();
        var project_id = $('#release-add select').val().replace('project-', '');
        if(release_name === ''){
            $(".toast-body").text('请输入产品名称');
            modal_release.hide();
            return toast.show();
        }else{
            $.ajax({
                type: 'post',
                url: '/api/add_release_model',
                data: {'release_name': release_name, 'project_id': project_id},
                headers: { 'X-CSRFToken': csrftoken },
                success: function(res) {
                    if (res.status !== 10000) {
                        $(".toast-body").text('创建失败: ' + res.message);
                    }else{
                        $(".toast-body").text('创建成功');
                        $('#release-content').load(' .row');
                    }
                    modal_release.hide();
                    return toast.show();
                },
            })
        }
    })

    // 新建项目
    $("#project-add .modal-footer .btn-primary").on('click', ()=>{
        var project_name = $('#project-name').val();
        if(project_name === ''){
            $(".toast-body").text('请输入项目名称');
            modal_project.hide();
            return toast.show();
        }else{
            $.ajax({
                type: 'post',
                url: '/api/add_release_project',
                data: {'project_name': project_name},
                headers: { 'X-CSRFToken': csrftoken },
                success: function(res) {
                    if (res.status !== 10000) {
                        $(".toast-body").text('创建失败: ' + res.message);
                    }else{
                        $(".toast-body").text('创建成功');
                        $('#release-content').load(' .row');
                        $('#release-add').load(' #release-add .modal-dialog');
                    }
                    modal_project.hide();
                    return toast.show();
                },
            })
        }
    })

})