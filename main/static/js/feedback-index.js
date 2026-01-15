// 反馈空间首页
$(document).ready(function() {

    // 项目现存反馈数量标志
    $.ajax({
        type: 'get',
        url: '/api/get_feedback_count',
        data: {'flag': 1},
        success: function(res){
            if(res.status == 10000){
                $('.p-title').each(function(){
                    let pid = $(this).attr('id').replace('p-', '');
                    let count = res.message[pid]
                    if(count == '0'){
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

})
