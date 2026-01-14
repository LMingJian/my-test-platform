$(document).ready(function () {

    sessionStorage.setItem('scrollTop-a', 0);
    sessionStorage.setItem('scrollTop-b', 0);
    sessionStorage.setItem('selected-n', 0);


    var toast = new bootstrap.Toast($(".toast"));
    var modal = new bootstrap.Modal(document.getElementById('projectModal'));
    const csrftoken = getCookie('csrftoken');

    $.extend({
        bug_count: function () {
            $.ajax({
                type: 'get',
                url: '/api/bug_count',
                data: { 'all': 1 },
                success: function (res) {
                    if (res.status == 10000) {
                        $('.p-title').each(function () {
                            let pid = $(this).attr('id').replace('p-', '');
                            let count = res.message[pid]
                            if (count == '0') {
                                return;
                            }
                            var ele_span = document.createElement('span');
                            ele_span.className = "badge rounded-pill bg-danger ms-2 pb-1";
                            ele_span.innerHTML = count;
                            $(this).append(ele_span);
                        })
                    }
                    return;
                }
            })
        },
    })

    // 项目现存 BUG 数量标志
    $.bug_count();

    // 创建项目
    $(".modal-footer .btn-primary").on('click', function () {
        var project_name = $('#project-name').val();
        if (project_name === '') {
            $(".toast-body").text('请输入名称');
            modal.hide();
            return toast.show();
        } else {
            $.ajax({
                type: 'post',
                url: '/api/create_test_project',
                data: { 'project_name': project_name, 'flag': 2 },
                headers: { 'X-CSRFToken': csrftoken },
                success: function (res) {
                    // 判断是否接收成功
                    if (res.status !== 10000) {
                        $(".toast-body").text('创建失败: ' + res.message);
                    } else {
                        $(".toast-body").text('创建成功');
                        $('#list-content').load(' .list-row');
                        $.bug_count();
                    }
                    modal.hide();
                    return toast.show();
                },
            })
        }
    })

    // 清理输入
    $('.modal').on('hidden.bs.modal', function () {
        $("input").val('');
    })

})