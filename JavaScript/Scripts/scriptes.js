$(document).ready(function () {
  var localDict = {
    'сваю': 'свою',
    'превет': 'привет',
    'дила': 'дела',
    'карова': 'корова',
    'малако': 'молоко',
    'сабака': 'собака',
    'краснае': 'красное',
    'яблока': 'яблоко',
    'програмирование': 'программирование',
    'ошыбка': 'ошибка',
    'ашибка': 'ошибка'
  };

  window.fix_spell = function (data) {
    if (!data || data.length === 0) return;

    var currentText = $('#text_field').val();

    data.forEach(function (elem) {
      if (elem.s && elem.s.length > 0) {
        currentText = currentText.replace(elem.word, elem.s[0]);
      }
    });

    $('#text_field').val(currentText);
  };

  function checkLocal(text) {
    var updatedText = text;
    $.each(localDict, function (wrong, right) {
      var regex = new RegExp('(^|\\s)' + wrong + '(?=\\s|$)', 'gi');
      updatedText = updatedText.replace(regex, function (match, p1) {
        return p1 + right;
      });
    });
    if (updatedText !== text) {
      $('#text_field').val(updatedText);
    }
  }

  $('#text_field').on('keyup', function (e) {
    if (e.keyCode === 32 || e.keyCode === 13) {
      var text = $('#text_field').val();
      if (text.trim().length > 0) {
        checkLocal(text);

        var url = 'https://yandex.net' 
                  + encodeURIComponent(text.trim()) 
                  + '&callback=fix_spell';
        
        $.ajax({
          url: url,
          dataType: 'jsonp',
          timeout: 2000
        });
      }
    }
  });
});
