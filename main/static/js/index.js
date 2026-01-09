$(document).ready(function(){
  // 基于准备好的dom，初始化echarts实例，且必须指定模板div的宽高
  var myChart = echarts.init(document.getElementById('echart1'));
  var toast = new bootstrap.Toast($(".toast"));

  $.extend({
    statistics: function(flag, pid=0){
        if(pid != 0){
          var data = {'flag': flag, 'pid': pid}
        }else{
          var data = {'flag': flag}
        }
        $.ajax({
            type: 'get',
            url: '/api/get_bug_statistics',
            data: data,
            success: function(res) {
                if (res.status !== 10000) {
                  $(".toast-body").text('数据获取失败');
                  toast.show();
                  myChart.hideLoading();
                  myChart.clear();
                }else{
                  myChart.hideLoading();
                  myChart.setOption(res.message, true);
                  if(pid != 0){
                    $('#echart-select-type').attr('disabled', false);
                  }
                }
            },
            error: function(){
              $(".toast-body").text('数据获取失败');
              toast.show();
              myChart.hideLoading();
              myChart.clear();
            }
        })
    },
  })

  // 加载初始统计数据
  myChart.showLoading();
  $.statistics(1);

  // 项目选择
  $('body').on('change', '#echart-select-project', function(){
    $('#echart-select-type').val(0);
    if(this.value == 0){
      myChart.clear();
      $('#echart-select-type').attr('disabled', true);
      return 0;
    }else if(this.value == 999){
      myChart.showLoading();
      $('#echart-select-type').attr('disabled', true);
      $.statistics(1);
    }else{
      myChart.showLoading();
      $.statistics(2, this.value.replace('h-', ''));
    }
  })

  // 时间
  $('body').on('change', '#echart-select-type', function(){
    var project = $('#echart-select-project').val();
    myChart.showLoading();
    pid = project.replace('h-', '');
    if(this.value == 0){
      flag = 2;
    }else if(this.value == 1){
      flag = 3;
    }
    $.statistics(flag, pid);
  })

  // 监听窗口事件，缩放时重建图表
  window.addEventListener('resize', () => {
    myChart.resize();
  });

})
