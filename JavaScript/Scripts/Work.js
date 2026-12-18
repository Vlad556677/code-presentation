<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <title>Калькулятор</title>
  <style>
    body { font-family: Arial, sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background: #f0f2f5; }
    .calculator { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); width: 300px; }
    #display { width: 100%; height: 50px; font-size: 24px; text-align: right; margin-bottom: 15px; border: 1px solid #ccc; padding: 8px; box-sizing: border-box; background: #fafafa; }
    .buttons { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
    button { padding: 18px; font-size: 18px; border: none; border-radius: 6px; background: #e0e0e0; cursor: pointer; }
    button:hover { background: #d0d0d0; }
    .operator { background: #ff9f43; color: white; }
    .operator:hover { background: #e68833; }
    .equals { background: #1dd1a1; color: white; grid-column: span 2; }
    .clear { background: #ee5253; color: white; }
  </style>
</head>
<body>
  <div class="calculator">
    <input type="text" id="display" readonly />
    <div class="buttons">
      <button class="clear" onclick="clearDisplay()">C</button>
      <button onclick="appendToDisplay('/')" class="operator">/</button>
      <button onclick="appendToDisplay('*')" class="operator">×</button>
      <button onclick="calculateResult()" class="equals">=</button>

      <button onclick="appendToDisplay('7')">7</button>
      <button onclick="appendToDisplay('8')">8</button>
      <button onclick="appendToDisplay('9')">9</button>
      <button onclick="appendToDisplay('-')" class="operator">-</button>

      <button onclick="appendToDisplay('4')">4</button>
      <button onclick="appendToDisplay('5')">5</button>
      <button onclick="appendToDisplay('6')">6</button>
      <button onclick="appendToDisplay('+')" class="operator">+</button>

      <button onclick="appendToDisplay('1')">1</button>
      <button onclick="appendToDisplay('2')">2</button>
      <button onclick="appendToDisplay('3')">3</button>
      <button onclick="appendToDisplay('.')" style="background:#e0e0e0;">.</button>

      <button onclick="appendToDisplay('0')" style="grid-column:span 2;">0</button>
      <button onclick="backspace()" style="background:#e0e0e0;">←</button>
    </div>
  </div>

  <script>
    const display = document.getElementById('display');

    function appendToDisplay(value) {
      display.value += value;
    }

    function clearDisplay() {
      display.value = '';
      
    }

    function backspace() {
      display.value = display.value.slice(0, -1);
    }

    function calculateResult() {
      try {
        display.value = eval(display.value).toString();
      } catch (e) {
        display.value = 'Ошибка';
      }
    }
  </script>
</body>
</html>
