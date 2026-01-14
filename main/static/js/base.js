// cookie 获取
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// 请求参数获取
function GetQueryString(name) {
    var reg = new RegExp("(^|&)" + name + "=([^&]*)(&|$)", "i");
    var r = window.location.search.substring(1).match(reg); // 获取url中"?"符后的字符串并正则匹配
    var context = "";
    if (r != null) {
        context = r[2];
    }
    reg = null;
    r = null;
    return context == null || context == "" || context == "undefined" ? "Null" : context;
}

$(document).ready(function(){
    console.log('ready!');

    // 侧边栏选择提示
    $("#sidebar-ul li a").hover(
      function(){
        $(this).removeClass("text-white");
        $(this).addClass("active");
      },
      function(){
        if(!$(this).hasClass("selected")){
          $(this).removeClass("active");
          $(this).addClass("text-white");
        }
      }
    )

    // 侧边栏选中提示
    $("#sidebar-ul li a").click(function(){
      if(!$(this).hasClass("selected")){
        $("#sidebar-ul li a").each(()=>{
          if($(this).hasClass("selected")){
            $(this).removeClass("selected");
            $(this).removeClass("active");
            $(this).addClass("text-white");
          }
        });
        $(this).addClass("selected");
      }
    })

    // 登出
    $("#logout").click(function(){
      $.ajax({
        url: '/api/logout',
        type: 'get',
        success: function (data) {
           if (data.status == 10000) {
             return $(window).attr('location', '/');
           }
        }
      })
    })
    
})