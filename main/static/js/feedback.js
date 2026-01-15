// 反馈工作页
$(document).ready(function(){

    var modal = new bootstrap.Modal(document.getElementById('addFeedback'));
    var modal2 = new bootstrap.Modal(document.getElementById('addFeedbackChat'));
    var modal3 = new bootstrap.Modal(document.getElementById('showFeedbackFile'));
    var toast = new bootstrap.Toast($(".toast"));
    const csrftoken = getCookie('csrftoken');
    let project_id = GetQueryString('id');
    let file_id = [] // 上传文件在数据库的ID

    // 返回按钮
    $('#back-button').click(function(){
        $(window).attr('location', '/feedback');
    })

    // 关闭 Modal 后清理输入
    $('.modal').on('hidden.bs.modal', function(){
        $('select').val('');
        $('input').val('');
        $('textarea').val('');
        $('#annexes .target img').remove();
        $('#showFeedbackFile .modal-body img').remove();
        document.querySelectorAll(".fileshow").forEach(item => {
            item.innerHTML = "";
        })
        document.querySelector(".history").innerHTML = ""
        file_id = [];
    })

    // 添加反馈
    $('#addFeedback .btn-primary').on('click', function(){
        let file_list = file_id.join(',');
        let department = $('#addFeedback .department').val();
        let user = $('#addFeedback .user').val();
        let content = $('#addFeedback textarea').val();
        let rank = $('#feedback_status').val();
        let version = $('#feedback_version').val();
        if(rank == '' || content == '' || version == ''){
            $(".toast-body").text('内容或状态为空');
            modal.hide();
            return toast.show();
        }
        $.ajax({
            url: 'api/add_feedback',
            type: 'post',
            dataType: 'json',
            data: { 'project': project_id, 'department': department, 'user': user, 'content': content, 'rank': rank, 'version': version, 'file': file_list},
            cache: false,
            headers: { 'X-CSRFToken': csrftoken },
            success: function (data) {
                if (data.status != 10000) {
                    $(".toast-body").text('出现异常');
                    modal.hide();
                    return toast.show();
                }else{
                    modal.hide();
                    return $('.container-body').load(' .row');
                }
            }
        });
    })

    // 添加反馈交流
    $('#addFeedbackChat .btn-primary').on('click', function(){ 
        let feedback = $('#addFeedbackChatTitle').attr('value');
        let department = $('#addFeedbackChat .department').val();
        let user = $('#addFeedbackChat .user').val();
        let content = $('#addFeedbackChat textarea').val();
        if(content == ''){
            $(".toast-body").text('内容为空');
            modal2.hide();
            return toast.show();
        }
        $.ajax({
            url: 'api/add_feedback_chat',
            type: 'post',
            dataType: 'json',
            data: { 'feedback': feedback, 'department': department, 'user': user, 'content': content},
            cache: false,
            headers: { 'X-CSRFToken': csrftoken },
            success: function (data) {
                if (data.status != 10000) {
                    $(".toast-body").text('出现异常');          
                }else{
                    $(".toast-body").text('success');
                }
                modal2.hide()
                return toast.show();
            }
        });
    })

    // 查看反馈交流
    $('body').on('click', '.col-4 .feedbackchat', function(){
        let feedback_id = $(this).attr('id').replace('feedback-', '');
        $('#addFeedbackChatTitle').attr('value', feedback_id);
        $.get("api/get_feedback_chat", { 'feedback': feedback_id }, function(data) {
            if(data.status == 10000){
                data.header.forEach((element, index) => {
                    let ele_span = document.createElement('span');
                    ele_span.className = "badge rounded-pill bg-primary";
                    ele_span.innerHTML = element;
                    let content_list = data.content[index].split('\n');
                    let ele_list = [];
                    content_list.forEach(e => {
                        let ele_p = document.createElement('p');
                        ele_p.innerHTML = e;
                        ele_list.push(ele_p);
                    })
                    $('.history').append(ele_span);
                    $('.history').append(ele_list);
                });
                return modal2.show();
            }else{
                $(".toast-body").text('出现异常');
                return toast.show();
            }
        });
    })

    // 切换反馈状态
    $('body').on('change', '.col-4 select', function(){
        let feedback_id = $(this).attr('id').replace('select-', '');
        let value = $(this).val();
        $.get("api/change_feedback_status", { 'feedback': feedback_id , 'status': value }, function(data) {
            if(data.status == 10000){
                return $('.container-body').load(' .row');
            }else{
                $(".toast-body").text('出现异常');
                return toast.show();
            }
        });
    })

    // 附件上传
    $('#annexes button').click(()=>{
        // 获取输入框中图片
        let img = $('#annexes .target img');
        if(img.length == 0){
            return;
        }else{
            $.each(img, (key, value) => {
                $.ajax({
                    url: 'api/upload_feedback',
                    type: 'post',
                    dataType: 'json',
                    data: { 'src': value.currentSrc },
                    cache: false,
                    headers: { 'X-CSRFToken': csrftoken },
                    success: function (data) {
                        if (data.status == 10000) {
                            file_id.push(data.message);
                            // 检查是否上传完毕
                            if( key == img.length - 1 ){
                                $('.tip').text('上传成功');
                                $('.fileshow').text(file_id.join(','));
                                setTimeout(() => {$('.tip').text('');}, 2500);
                                img.remove();
                            }
                            return;
                        }
                    }
                })
            })
        }
    })

    // 查看反馈附件
    $('body').on('click', '.col-4 .feedbackfile', function(){   
        let feedback_id = $(this).attr('id').replace('feedbackFile-', '');
        $('#showFeedbackFileTitle').attr('value', feedback_id);
        $.get("api/get_feedback_file", {'fid': feedback_id}, function(data){
            if(data.status == 10000){
                data.message.forEach((value)=>{
                    let ele = document.createElement('img');
                    ele.src = 'media/feedback/'+value;
                    ele.alt = '';
                    $('#showFeedbackFile .modal-body').append(ele);
                });
            }
            modal3.show();
        })
    })

    // 在查看附件 Model 中添加附件
    $('#showFeedbackFile button').click(()=>{
        let feedback_id = $('#showFeedbackFileTitle').attr('value');
        let img = $('#showFeedbackFile .target img');
        if(img.length == 0){
            return;
        }else{
            $.each(img, (key, value) => {
                $.ajax({
                    url: 'api/upload_feedback',
                    type: 'post',
                    dataType: 'json',
                    data: { 'src': value.currentSrc, 'fid': feedback_id},
                    cache: false,
                    headers: { 'X-CSRFToken': csrftoken },
                    success: function (data) {
                        if (data.status != 10000) {
                            if( key == img.length - 1 ){
                                $(".toast-body").text('出现异常');
                                modal3.hide();
                                return toast.show();
                            }
                            return;
                        }else{
                            file_id.push(data.message);
                            if( key == img.length - 1 ){
                                $(".toast-body").text('成功上传');
                                modal3.hide();
                                return toast.show();
                            }
                            return;
                        }
                    }
                })
            })
        }
    })

})
