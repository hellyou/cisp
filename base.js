/** 屏蔽键盘 **/
document.onkeydown=function(e){
    var event = e||window.event;
    //屏蔽F5，F11，F12，shift+F10
    if ((event.keyCode==116)||(event.keyCode==122)||(event.keyCode==123)||(event.shiftKey && event.keyCode==121)||(event.ctrlKey)){
        event.keyCode=0;
        event.returnValue=false;
    }
}
if (window.Event){
    document.captureEvents(Event.MOUSEUP);
    function nocontextmenu(){
        event.cancelBubble = true
        event.returnValue = false;
        return false;
    }
}
function norightclick(e){
    if(window.Event){
        if(e.which == 2 || e.which == 3)
            return false;
    }else if(event.button == 2 || event.button == 3){
        event.cancelBubble = true
        event.returnValue = false;
        return false;
    }
}
document.oncontextmenu = nocontextmenu; // for IE5+
document.onmousedown = norightclick; // for all others

//禁用onselectstart事件从网页选取内容
document.onselectstart = function(){
    event.cancelBubble = true
    event.returnValue = false;
    return false;
}
//禁用oncopy事件复制
document.oncopy = function(){
    event.cancelBubble = true
    event.returnValue = false;
    return false;
}

//禁用backsapce、键盘、鼠标手势等产生的后退动作
history.pushState(null, null, document.URL);
window.addEventListener('popstate', function () {
    history.pushState(null, null, document.URL);
});

//禁止移动端物理返回键
if (window.history && window.history.pushState) {
    $(window).on('popstate',function(){
        window.history.pushState('forward',null,' ');
        window.history.forward(1); });
}
window.history.pushState('forward',null,' ');//在IE中必须得有这两行
window.history.forward(1);
$(function(){
    //综合题库答题卡高度及定位
    var answerCardH;
    var testListH = $('.test-list').outerHeight();
    var windowH = $(window).height();
    console.log(testListH)
    console.log(windowH)
    if(testListH >= windowH){
        answerCardH = windowH - 100;
    }else{
        answerCardH = testListH -70;
    }
    $('#practiceanswercard ul').outerHeight(answerCardH);
    var scrollH = $(document).scrollTop();
    var scrollTop = scrollH - 120;
    if(scrollH > 120){
        $('#practiceanswercard').addClass('answercard-fix');
        $('#practiceanswercard').css('top', scrollTop + 'px');
    }else{
        $('#practiceanswercard').removeClass('answercard-fix')
    }
    $(document).scroll(function() {
        var scrollH = $(document).scrollTop();
        var scrollTop = scrollH - 120;
        if(scrollH > 120) {
            $('#practiceanswercard').addClass('answercard-fix');
            $('#practiceanswercard').css('top', scrollTop + 'px');
        }else{
            $('#practiceanswercard').removeClass('answercard-fix')
        }
    });

    /**综合题库选项点击**/
    $('#all-list .options li').click(function(){
        if($('.test-type').attr('type')=='2'||$('.test-type').attr('type')=='5'){
            $(this).toggleClass('select');
        }else{
            if(!$(this).hasClass('select')){
                $(this).addClass('select').siblings().removeClass('select');
                question_verify();
            }
        }
    });
    /** 移除错题 **/
    $('body').on('click','.error-remove',function(){
        var questionid = $('.test-list .stem').attr('question');
        $.ajax({
            url : '/exam/error_remove',
            type : "POST",
            data : {'id':questionid,'_token':$('#_token').text()},
            success:function(data){
                if(data==1){
                    alert('该错题已移除');
                    window.location.reload();
                }else if(data==2){
                    alert('移除失败，请联系管理员');
                }
            }
        });
    });
    /** 点击收藏 **/
    $('#collection').click(function(){
        var questionid = $('.test-item').find('.stem').attr('question');
        var is_collection = $('.test-item').find('.stem').attr('collection');
        var url = '';
        var tip;
        var collection = '';
        console.log(is_collection);
        if(is_collection==1){
            url='/exam/d_collection';
            $(this).removeClass('collection-on');
            $(this).addClass('collection');
            collection='0';
            tip = '已取消收藏！';
        }else if(is_collection==0){
            url='/exam/q_collection';
            $(this).removeClass('collection');
            $(this).addClass('collection-on');
            collection='1';
            tip = '已加入收藏';
        }
        $.ajax({
            url : url,
            type : "POST",
            data : {'id':questionid,'_token':$('#_token').text()},
            success:function(data){
                if(data==1){
                    alert(tip);
                    $('.test-item').find('.stem').attr('collection',collection);
                }else{
                    alert(tip+'失败，请联系管理员');
                }
            }
        });
    })
    /** 问题纠错 **/
    $('body').on('click','.error-correction',function(){
        // var questionid = $('.test-list .stem').attr('question');
        // $.ajax({
        //     url : '/exam/error_correction',
        //     type : "POST",
        //     data : {'id':questionid,'_token':$('#_token').text()},
        //     success:function(data){
        //         if(data==1){
        //             alert('感谢您的反馈，预祝顺利通过考试！');
        //         }else if(data==2){
        //             alert('重复提交');
        //         }else{
        //             alert('纠错失败，请联系管理员！');
        //         }
        //     }
        // });
        const id = $('.test-list .stem').attr('question');
        const _token = $('#_token').text();
        const dialog = document.createElement('dialog');
        dialog.innerHTML = `
            <form name="feedback" title="纠错反馈">
                <input type="hidden" name="id" value="${id}">
                <input type="hidden" name="_token" value="${_token}">
                <label title="错误类型">
                    <select name="error_type">
                        <option>题干表述不清/有歧义</option>
                        <option>选项错误（无正确答案、选项重复）</option>
                        <option>答案错误</option>
                        <option>图片/图表显示错误或与题干不符</option>
                        <option>知识性错误（违背科学原理/事实）</option>
                        <option>其他</option>
                    </select>
                </label>
                <label title="详细内容">
                    <textarea name="error_detail" maxlength="200"  placeholder="请填写详细内容"></textarea>
                </label>
                <p>
                    <button type="button" name="cancel">取消</button>
                    <button type="button" name="submit">提交</button>
                </p>
            </form>`;
        document.body.appendChild(dialog).showModal();
        const feedback = dialog.querySelector('form');
        feedback.addEventListener('click',({target})=>{
            if(target.tagName !== 'BUTTON'){
                return false;
            }
            if(target.name === 'submit'){
                if(feedback.elements.namedItem('error_detail').value.trim()===''){
                    alert('详细内容不能未空');
                    return false;
                }
                const data = {};
                new FormData(feedback).entries().forEach(([key,value])=>{
                    data[key] = value;
                });
                $.ajax({
                    url : '/exam/error_correction',
                    type : "POST",
                    data : data,
                    success:function(data){
                        if(data==1){
                            dialog.remove();
                            alert('感谢您的反馈，预祝顺利通过考试！');
                        }else if(data==2){
                            alert('重复提交');
                        }else{
                            alert('纠错失败，请联系管理员！');
                        }
                    }
                });
            }else{
                dialog.remove();
            }
        })
    });
    //综合题库上一题
    $('.practive-prev').click(function(){
        var textIndex = parseInt($('.test-item .currnum').text());
        if(textIndex > 1){
            practiceRequest($('#practiceanswercard li').eq(textIndex-2).attr('option'),$('#practiceanswercard').attr('type'));
        }
    });
    $('.practive-next').click(function(){
        var textIndex = parseInt($('.test-item .currnum').text());
        if(textIndex < $('.test-item .totalnum').text()){
            practiceRequest($('#practiceanswercard li').eq(textIndex).attr('option'),$('#practiceanswercard').attr('type'));
        }
    });
    /**
     * 综合题库 答题卡提交请求
     */
    $('#practiceanswercard li').click(function(){
        practiceRequest($(this).attr('option'),$('#practiceanswercard').attr('type'));
    })
    /**
     * 综合题库 提交请求
     */
    function practiceRequest(option,type){
        window.location.href='/practive/change_pointer?option='+option+'&type='+type;
    }
    /** 综合题库 提交 **/
    $('.multiple-smt').click(function(){
        if($('.test-type').attr('type')!=4){
            question_verify();
        }else{
            get_answer();
        }
    });
    $('.analysis-model').click(function(){
        var jump = window.location.href.split('?')[0];
        location.href=jump+'?model=1';
    });
    $('.practice-model').click(function(){
        location.href = window.location.href.split('?')[0];
    });
    function question_verify(){
        var selectoptions='';
        var options='';
        $('.options').find('.select').each(function(){
            options += $(this).find('span').attr('option') + ',';
            selectoptions += $(this).find('span').text() + ' ';
        })
        options = options.substring(0,options.lastIndexOf(','));
        idc = $('.options').attr('idc')+'-'+options;
        $.ajax({
            url:'/practive/question_verify',
            type:'post',
            data:{'idc':idc,type:1,'_token':$('#_token').text()},
            success:function(data){
                var data = JSON.parse(data);
                var analysis;
                if(data.analysis == null){
                    analysis = '暂无解析';
                }else{
                    analysis = data.analysis;
                }
                var judge_img='';
                var rightoptions='';//正确的选项串
                if(data.code == 0){//回答错误
                    var answerids = data.answer.split(',');//切割选项串
                    $.each(answerids,function(index,element){
                        rightoptions += $('#option'+answerids[index]).find('span').text() + ' ';
                    });
                    if(selectoptions.length>0){
                        judge_img='<div class="judge-result-wrong"><img src="/statics/images/exam/pc/wrongico.png" />回答错误</div>';
                    }else{
                        judge_img='<div class="judge-result-noanswer"><img src="/statics/images/exam/pc/noanswerico.png" />未答</div>';
                    }
                }else if(data.code == 1){//回答正确
                    rightoptions= selectoptions;
                    judge_img='<div class="judge-result-right"><img src="/statics/images/exam/pc/rightico.png" />回答正确</div>';
                }
                $('.analysis').html('<div class="judge-result">'+judge_img+'<div class="answer-contrast-right">正确答案：<span>'+rightoptions+'</span></div>\n' +
                    '\t\t\t\t\t\t<div class="answer-contrast-select">你的答案：<span>'+selectoptions+'</span></div>\n' +
                    '\t\t\t\t\t</div>\n' +
                    '\t\t\t\t\t<div class="analysis-det">\n' +
                    '\t\t\t\t\t\t<h3>解析</h3>\n' +
                    '\t\t\t\t\t\t<div class="analysis-content">'+analysis+'</div></div>');

            },
        });
    }
    function get_answer(){
        var myanswer = $('.answerarea').val();
        $.ajax({
            url:'/practive/get_answer',
            type:'post',
            data:{'questionid':$('.stem').attr('question'),'_token':$('#_token').text()},
            success:function(data){
                var data = JSON.parse(data);
                if(data.code ==1){
                    $('.analysis').html('<div class="answer-contrast-qa">\n' +
                        '\t\t\t\t\t\t<h3>你的答案</h3>\n' +
                        '\t\t\t\t\t\t<div class="analysis-content">'+myanswer+'</div>\n' +
                        '\t\t\t\t\t</div>\n' +
                        '\t\t\t\t\t<div class="analysis-det">\n' +
                        '\t\t\t\t\t\t<h3>正确答案</h3>\n' +
                        '\t\t\t\t\t\t<div class="analysis-content">'+data.answer+'</div>\n' +
                        '\t\t\t\t\t</div>\n' +
                        '\t\t\t\t\t<div class="analysis-det">\n' +
                        '\t\t\t\t\t\t<h3>解析</h3>\n' +
                        '\t\t\t\t\t\t<div class="analysis-content">'+data.analysis+'</div>\n' +
                        '\t\t\t\t\t</div>');
                }
            },
        });
    }
    //模拟考试上一题
    $('.mock-prev').click(function(){
        var textIndex = parseInt($('.test-item .currnum').text());
        var testType = $('.test-item .test-type div:first');
        if(textIndex > 1){
            var prevQ = $('#examanswercard li').eq(textIndex-2).attr('option');
            if(prevQ.split('-')[1]==5){
                var now = $('#examanswercard  [qid="'+prevQ.split('-')[0]+'"]').first().text();
                console.log(now);
                get_question(prevQ,now,$('.test-item .totalnum').text());
            }else{
                get_question(prevQ,textIndex-1,$('.test-item .totalnum').text());
            }

        }
    });
    $('.mock-next').click(function(){
        var textIndex = parseInt($('.test-item .currnum').text());
        var testType = $('.test-item .test-type div:first');
        if(textIndex < $('.test-item .totalnum').text()){
            if(testType.hasClass('combination')){
                var cardLi = $('#examanswercard li:gt('+(textIndex-1)+')').not('[qid='+$('.stem').attr('question')+']').first();
                get_question(cardLi.attr('option'),parseInt(cardLi.text()),$('.test-item .totalnum').text());
            }else{
                get_question($('#examanswercard li').eq(textIndex).attr('option'),textIndex+1,$('.test-item .totalnum').text());
            }

        }
    });

    /** 模拟考试 **/
    $('#mock-exam .options,#mock-exam .combinationUl').on('click','li',function(){

        var testItem = $(this).parents('.test-item');
        var totalNum = $(testItem).find('.totalnum').text();
        var testType = $(testItem).find('.test-type div').eq(0);
        var currNum = $(testItem).find('.currnum').text();
        var option = '';
        if($(testType).hasClass('single')){
            $(this).addClass('select').siblings().removeClass('select');
        }else if($(testType).hasClass('multiple')){
            $(this).toggleClass('select');
        }else if($(testType).hasClass('combination')){
            $(this).addClass('select').siblings().removeClass('select');
            $('.combinationUl').find('.options').find('.select').find('span').each(function(){
                option += $(this).attr('option') + ',';
            })
        }
        if($(this).parent().find('.select').length > 0 && !$(testType).hasClass('combination')){
            $(this).parent().find('.select').find('span').each(function(){

                option += $(this).attr('option') + ',';
            })
        }

        option = option.substring(0,option.lastIndexOf(','));
        option = option != ''?option:option = 'x';

        var answerCardOption = $('#examanswercard li').eq(currNum - 1).attr('option');
        //取最后一个横线后的内容
        var defaultAnswer = answerCardOption.substring(answerCardOption.lastIndexOf('-')+1);
        //替换最后出现的字符
        defaultAnswer = new RegExp('(.*)' + defaultAnswer)
        var answerCardOption = answerCardOption.replace(defaultAnswer, '$1'+option);
        if($(testType).hasClass('combination')){
            $('#examanswercard  [qid="'+$('.stem').attr('question')+'"]').attr('option',answerCardOption);
            $('#examanswercard  [qid="'+$('.stem').attr('question')+'"]').addClass('ok');
        }else{
            $('#examanswercard li').eq(currNum - 1).attr('option',answerCardOption);
            $('#examanswercard li').eq(currNum - 1).addClass('ok');
        }

        if(($(testItem).index() + 1) != totalNum){
            if($(testType).hasClass('single')){
                var index = parseInt(currNum)+1;
                if(index>totalNum){

                }else{
                    var option = $('#examanswercard li:nth-child('+index+')').attr('option');
                    get_question(option,index,parseInt(totalNum));
                }

            }
        }

    })
    /** 答题卡题号点击 **/
    $('#examanswercard li').click(function(){
        var index = $(this).index();
        var option = $(this).attr('option');
        var currNum = parseInt($(this).text());
        var totalNum = parseInt($('.totalnum').text());
        get_question(option,currNum,totalNum);
        $('.answercard-wrap').hide();
        $('.wrap').fadeIn();
        isCollection(index);
    });
    $('.test-item').on('blur','.mockanswerarea',function(){
        var testItem = $(this).parents('.test-item');
        var totalNum = $(testItem).find('.totalnum').text();
        var currNum = $(testItem).find('.currnum').text();
        var answerCardOption = $('#examanswercard li').eq(currNum - 1).attr('option');
        var option = encodeURI($(this).val());
        option = $.base64.encode(option);
        //取最后一个横线后的内容
        var defaultAnswer = answerCardOption.substring(answerCardOption.lastIndexOf('-')+1);
        //替换最后出现的字符
        defaultAnswer = new RegExp('(.*)' + defaultAnswer);
        var answerCardOption = answerCardOption.replace(defaultAnswer, '$1'+option);
        $('#examanswercard li').eq(currNum - 1).attr('option',answerCardOption);
        $('#examanswercard li').eq(currNum - 1).addClass('ok');
    });
    /** 模拟考试保存进度 **/
    $('.savebtn').click(function(){
        $('.savepopup').fadeIn();
    })
    $('.savepopup-cancel').click(function(){
        $('.savepopup').fadeOut();
    })
    $('.savepopup-ok').click(function(){
        var mockAnswerList = []
        $('#examanswercard li').each(function(){
            mockAnswerList.push($(this).attr('option'));
        })
        var eIndex =  $('.test-list').attr('e-data');
        var sec = $('.times span').text();
        $.ajax({
            url : '/exam/mark_exam',
            type : "POST",
            data : {'result':JSON.stringify(mockAnswerList),'sec':sec,'index':eIndex,'save':1,'_token':$('#_token').text()},
            success:function(data){
                if(data.code==0){
                    alert(data.message);
                }else{
                    var url = '/'+$('#mock-exam').attr('clienttype')+'/course'+data+'/exam/';
                    window.location.href=url;
                }
            }
        });
    });

    answerSubmit = function(){
        var mockAnswerList = [];
        $('#examanswercard li').each(function(){
            mockAnswerList.push($(this).attr('option'));
        })
        var eIndex =  $('.test-list').attr('e-data');
        var sec = $('.times span').text();
        $.ajax({
            url : '/exam/mark_exam',
            type : "POST",
            data : {'result':JSON.stringify(mockAnswerList),'sec':sec,'index':eIndex,'_token':$('#_token').text()},
            success:function(data){
                console.log(data);
                if(data.code==0){
                    alert(data.message);
                }else{
                    var url = '/'+$('#mock-exam').attr('clienttype')+'/exam/exam_result?examid='+data;
                    window.location.href=url;
                    // window.location.href="javascript:history.go(-1)";
                }
            }
        });
    }
    $('.answercard-btn').click(function(){
        answerSubmit();
    });

    /** 练习历史&错题练习&我的收藏 切换 **/
    $('.history-exam li').click(function(){
        var index = $(this).index();
        $(this).addClass('active').siblings().removeClass('active');
        $('.history-det').hide();
        $('.history-det').eq(index).fadeIn();
    });

});
//判断收藏状态
function isCollection(testIndex){
    var is_collection = $('.test-item').eq(testIndex).find('.stem').attr('collection');
    if(is_collection==1){
        $('#collection').removeClass('collection');
        $('#collection').addClass('collection-on');
    }else if(is_collection==0){
        $('#collection').removeClass('collection-on');
        $('#collection').addClass('collection');
    }
}
function initMockExam(){
    isCollection(0);
    //倒计时，秒转换为时分秒
    var totalTime = $('.times span').text();
    setTimeout(function(){$('.times span').fadeIn();},1000);
    var interval = setInterval(function(){
        if(totalTime > 0){
            totalTime = totalTime - 1;
            var hours = parseInt(totalTime / 60 / 60 % 24);
            hours = hours >= 10 ? hours : '0'+hours;
            var minutes = parseInt(totalTime / 60 % 60);
            minutes = minutes >= 10 ? minutes : '0'+minutes;
            var seconds = parseInt(totalTime % 60);
            seconds = seconds >= 10 ? seconds : '0'+seconds;
            $('.times span').html(hours + ":" + minutes + ":" + seconds);
        }else{
            clearInterval(interval);
            answerSubmit();
            alert('考试时间结束，结果将自动提交！');
        }
    },1000);
    examcheck();
    initAnswerCard();
}
/** 模拟考试初始化答题卡 **/
function initAnswerCard(){
    get_question($('#examanswercard li:first').attr('option'),1,$('.test-item .totalnum').text());
    $('#examanswercard li').each(function(){
        var answerCardOption = $(this).attr('option');
        var answer = answerCardOption.substring(answerCardOption.lastIndexOf('-')+1);
        if(answer != 'x'){
            $(this).addClass('ok');
        }
    })
}
/*
    *获取题目信息
     */
function get_question(option,now,totalnum){
    var info = option.split('-');
    var answer = option.split('-').pop();
    var qid = info[0];
    var post_type = $('.test-list').attr('type');//1：模拟考试;2:考试解析3:错题解析4:收藏解析
    $.ajax({
        url:'/exam/get_question',
        type:'get',
        data:{'qid':qid,'type':post_type,'_token':$('#_token').text()},
        success:function(data){
            info = JSON.parse(decodeURIComponent($.base64.decode(data)));
            // console.log(info);
            if(info['id'].length<1||info['type']<1||info['question']<1||info['option']<1){
                alert('试题加载失败，请联系管理员');
            }else{
                var type ;
                switch (info['type']){
                    case 1:
                        type = '<div class="single">【单选题】';
                        break;
                    case 2:
                        type = '<div class="multiple">【多选题】';
                        break;
                    case 3:
                        type = '<div class="single">【判断题】';
                        break;
                    case 4:
                        type = '<div class="qa">【问答题】';
                        break;
                    case 5:
                        type = '<div class="combination">【组合单选题】';
                        break;
                }
                if(info['score'] ==null||post_type==4||info['accuracyType']==2){
                    var score_text = ' ';
                }else{
                    var score_text = ' 【'+info['score']+'分】';
                }
                type = type+score_text+'</div><div class="number"><span class="currnum">'+now+'</span>/<span class="totalnum">'+totalnum+'</span></div>';
                $('.test-type').html(type);

                var question = info['question'];
                $('.stem').html(question);
                $('.stem').attr('question',info['id']);
                $('.stem').attr('collection',info['is_collection']);
                $('.options').html('');
                $('.combinationUl').html('');
                $('.mockanswerarea').remove();
                if(info['type']==4){
                    if(answer =='x'){
                        answer='';
                    }else{
                        answer = decodeURIComponent($.base64.decode(answer));
                    }
                    if(post_type==1){

                        var qa ='<textarea name="qa" class="answerarea mockanswerarea"></textarea>';
                        $('.test-item').append(qa);
                        $('.mockanswerarea').val(answer);
                    }else if(post_type==2){
                        var analysis_html='<div class="judge-result-right">案例分析题不支持自动判分</div>';
                        analysis_html += '<div class="answer-contrast-qa">'+info.answer+'</div>'
                    }else if(post_type==3){
                        var analysis_html='';
                    }else if(post_type==4){
                        var analysis_html='';
                        analysis_html += '<div class="answer-contrast-qa">'+info.answer+'</div>'
                    }

                }else if(info['type']==5){
                    var charactor = new Array('A','B','C','D','E','F','G','H','I','J','K','L','M','N');
                    var answer_arr = answer.split(',');
                    // console.log(info)
                    $.each(info['options'],function(combination,options){
                        var combinationTitle = '<div class="stem-list">问题'+combination+'</div><ul did="'+info['id']+'-'+combination+'" class="options">';
                        $.each(options,function(key,option){
                            if($.inArray(String(option['id']),answer_arr) ==-1){
                                var ot = '<li><span option="'+option['id']+'">'+charactor[key]+'.</span><p>'+option['option']+'</p></li>';
                            }else{
                                var ot = '<li class="select"><span option="'+option['id']+'">'+charactor[key]+'.</span><p>'+option['option']+'</p></li>';
                            }
                            combinationTitle+=ot;
                        })
                        $('.combinationUl').append(combinationTitle+'</ul>');
                    })
                    if(post_type ==2 ||post_type==3) {
                        var right_answer_arr = info['answer'].split(',');
                        var rightanswer = '';
                        for (j = 0, len = right_answer_arr.length; j < len; j++) {
                            $('span[option=' + right_answer_arr[j] + ']').parent().addClass('rightanswer');
                            rightanswer += $('span[option=' + right_answer_arr[j] + ']').text().replace(/\./g, ' ');
                        }
                        var tiptype = '';
                        var tip = '';
                        if (post_type == 2) {
                            if (answer == 'x' || answer == '') {
                                tiptype = 'noanswer';
                                tip = '未答';
                            } else if (info['answer'] == answer) {
                                tiptype = 'right';
                                tip = '答对';
                            } else {
                                tiptype = 'wrong';
                                tip = '答错';
                            }
                        } else if (post_type == 3) {
                            tiptype = 'wrong';
                            tip = '错误记录';
                        }
                        var analysis_html = '<div class="judge-result"> <div class="judge-result-'+tiptype+'"><img src="/statics/images/exam/pc/'+tiptype+'ico.png"/>'+tip+'</div>';
                        analysis_html +='<div class="answer-contrast-right">正确答案：<span>'+rightanswer+'</span></div>';
                        var answer_arr = answer.split(',');
                        var myanswer='';
                        for(j = 0,len=answer_arr.length; j < len; j++) {
                            myanswer += $('span[option='+answer_arr[j]+']').text().replace(/\./g,' ');
                        }
                        analysis_html +='<div class="answer-contrast-select">你的答案：<span>'+myanswer+'</span></div></div>';
                    }else if(post_type==4){
                        var right_answer_arr = info['answer'].split(',');
                        for(j = 0,len=right_answer_arr .length; j < len; j++) {
                            $('span[option='+right_answer_arr[j]+']').parent().addClass('rightanswer');
                        }
                        var analysis_html='';
                    }
                }else{
                    var charactor = new Array('A','B','C','D','E','F','G','H','I','J','K','L','M','N');
                    //console.log(info)
                    var answer_arr = answer.split(',');
                    for(j = 0,len=info['option'].length; j < len; j++) {
                        if($.inArray(String(info['option'][j]['id']),answer_arr) ==-1){
                            var ot = '<li><span option="'+info['option'][j]['id']+'">'+charactor[j]+'.</span><p>'+info['option'][j]['option']+'</p></li>';
                        }else{
                            var ot = '<li class="select"><span option="'+info['option'][j]['id']+'">'+charactor[j]+'.</span><p>'+info['option'][j]['option']+'</p></li>';
                        }
                        $('.options').append(ot);
                    }
                    if(post_type ==2 ||post_type==3){
                        var right_answer_arr = info['answer'].split(',');
                        var rightanswer='';
                        for(j = 0,len=right_answer_arr .length; j < len; j++) {
                            $('span[option='+right_answer_arr[j]+']').parent().addClass('rightanswer');
                            rightanswer += $('span[option='+right_answer_arr[j]+']').text().replace(/\./g,' ');
                        }
                        var tiptype='';var tip='';
                        if(post_type ==2){
                            if(answer=='x'|| answer==''){
                                tiptype='noanswer';
                                tip = '未答';
                            }else if(info['answer']==answer){
                                tiptype = 'right';
                                tip = '答对';
                            }else{
                                tiptype='wrong';
                                tip = '答错';
                            }
                        }else if(post_type==3){
                            tiptype='wrong';
                            tip = '错误记录';
                        }
                        var analysis_html = '<div class="judge-result"> <div class="judge-result-'+tiptype+'"><img src="/statics/images/exam/pc/'+tiptype+'ico.png"/>'+tip+'</div>';
                        analysis_html +='<div class="answer-contrast-right">正确答案：<span>'+rightanswer+'</span></div>';
                        var answer_arr = answer.split(',');
                        var myanswer='';
                        for(j = 0,len=answer_arr.length; j < len; j++) {
                            myanswer += $('span[option='+answer_arr[j]+']').text().replace(/\./g,' ');
                        }
                        analysis_html +='<div class="answer-contrast-select">你的答案：<span>'+myanswer+'</span></div></div>';
                    }else if(post_type==4){
                        var right_answer_arr = info['answer'].split(',');
                        for(j = 0,len=right_answer_arr .length; j < len; j++) {
                            $('span[option='+right_answer_arr[j]+']').parent().addClass('rightanswer');
                        }
                        var analysis_html='';
                    }
                }
                if(post_type==2||post_type==3||post_type==4){
                    if(info['analysis']==null){//有解析
                        info['analysis'] = '无'
                    }
                    analysis_html += '<div class="analysis-det"><h3>参考解析</h3><div class="analysis-content">'+info['analysis']+'</div></div>';
                    $('.analysis').html(analysis_html);
                }
                if(info['is_collection']==1){
                    $('#collection').removeClass('collection');
                    $('#collection').addClass('collection-on');
                }else if(info['is_collection']==0){
                    $('#collection').removeClass('collection-on');
                    $('#collection').addClass('collection');
                }
            }
            //模拟考试答题卡高度及定位
            var answerCardH;
            var testListH = $('.test-list').outerHeight();
            var windowH = $(window).height();
            console.log(testListH)
            console.log(windowH)
            if(testListH >= windowH){
                answerCardH = windowH - 169;
            }else{
                answerCardH = testListH - 162;
            }
            $('#examanswercard ul').outerHeight(answerCardH);
            var scrollH = $(document).scrollTop();
            var scrollTop = scrollH - 120;
            if(scrollH > 120) {
                $('#examanswercard').addClass('answercard-fix');
                $('#examanswercard').css('top', scrollTop + 'px');
            }else{
                $('#examanswercard').removeClass('answercard-fix')
            }
            $(document).scroll(function() {
                var scrollH = $(document).scrollTop();
                var scrollTop = scrollH - 120;
                if(scrollH > 120) {
                    $('#examanswercard').addClass('answercard-fix');
                    $('.answercard-fix').css('top', scrollTop + 'px');
                }else{
                    $('#examanswercard').removeClass('answercard-fix')
                }
            });
        },
    });
}

function examcheck(){
    $.ajax({
        url : '/exam/exam_check',
        type : "POST",
        data : {'_token':$('#_token').text()},
        success:function(data){
            if(data==1){
                window.location.reload();
            }
        }
    });
}


