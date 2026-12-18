<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<style>
  body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f4f7f9;
    color: #333;
    line-height: 1.6;
    margin: 0;
    padding: 20px;
  }
  .container {
    max-width: 750px;
    margin: 0 auto;
    background: #ffffff;
    padding: 30px;
    border-radius: 10px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }
  h1, h2 {
    color: #1a73e8;
    border-bottom: 2px solid #e8f0fe;
    padding-bottom: 8px;
  }
  .theory-box {
    background-color: #e8f0fe;
    border-left: 5px solid #1a73e8;
    padding: 15px 20px;
    margin-bottom: 25px;
    border-radius: 4px;
  }
  .theory-box code {
    background: #fff;
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: bold;
    color: #d93025;
  }
  .question-card {
    background: #fafafa;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    padding: 15px 20px;
    margin-bottom: 20px;
    transition: border-color 0.3s;
  }
  .question-title {
    font-weight: bold;
    font-size: 1.05em;
    margin-bottom: 12px;
  }
  .option-label {
    display: block;
    margin-bottom: 8px;
    cursor: pointer;
    padding: 6px 10px;
    border-radius: 5px;
  }
  .option-label:hover {
    background-color: #f1f3f4;
  }
  .text-input {
    width: 95%;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 5px;
    font-family: monospace;
    font-size: 1em;
  }
  .btn {
    background-color: #1a73e8;
    color: white;
    border: none;
    padding: 12px 24px;
    font-size: 1.05em;
    border-radius: 6px;
    cursor: pointer;
    margin-right: 10px;
    transition: background 0.2s;
  }
  .btn:hover {
    background-color: #1557b0;
  }
  .btn-reset {
    background-color: #5f6368;
  }
  .btn-reset:hover {
    background-color: #3c4043;
  }
  .result-box {
    margin-top: 25px;
    padding: 20px;
    border-radius: 8px;
    font-size: 1.15em;
    font-weight: bold;
    display: none;
  }
  .correct {
    border-color: #34a853 !important;
    background-color: #e6f4ea !important;
  }
  .incorrect {
    border-color: #ea4335 !important;
    background-color: #fce8e6 !important;
  }
  .feedback {
    margin-top: 8px;
    font-size: 0.9em;
    font-weight: bold;
  }
</style>
</head>
<body>

<div class="container">
  <h1>Введение в базы данных и язык SQL</h1>
  
  <div class="theory-box">
    <p><strong>База данных (БД)</strong> — это организованная структура, предназначенная для хранения, изменения и обработки взаимосвязанной информации (чаще всего в виде таблиц со строками и столбцами).</p>
    <p><strong>SQL (Structured Query Language)</strong> — язык структурированных запросов, используемый для работы с реляционными базами данных. Основные команды:</p>
    <ul>
      <li><code>SELECT</code> — выборка данных из таблицы.</li>
      <li><code>FROM</code> — указание имени таблицы, откуда берутся данные.</li>
      <li><code>WHERE</code> — фильтрация строк по заданному условию.</li>
      <li><code>INSERT INTO</code> — добавление новых записей в таблицу.</li>
      <li><code>UPDATE</code> — изменение существующих данных.</li>
      <li><code>DELETE</code> — удаление записей.</li>
    </ul>
  </div>

  <h2>Интерактивный тест по SQL</h2>
  <div id="quiz-container"></div>

  <button class="btn" id="submit-btn">Проверить ответы</button>
  <button class="btn btn-reset" id="reset-btn">Пройти заново</button>

  <div class="result-box" id="result-box"></div>
</div>

<script>
  // 1. Массив данных с вопросами (модель данных)
  const quizData = [
    {
      type: "radio",
      question: "1. Как расшифровывается аббревиатура SQL?",
      options: [
        "Simple Query Language",
        "Structured Query Language",
        "System Question Logic",
        "Standard Quick List"
      ],
      answer: 1
    },
    {
      type: "radio",
      question: "2. Какой оператор используется для извлечения данных из базы данных?",
      options: [
        "GET",
        "EXTRACT",
        "SELECT",
        "OPEN"
      ],
      answer: 2
    },
    {
      type: "radio",
      question: "3. Какое ключевое слово используется для фильтрации записей по условию?",
      options: [
        "FILTER",
        "WHERE",
        "ORDER BY",
        "GROUP BY"
      ],
      answer: 1
    },
    {
      type: "text",
      question: "4. Напишите SQL-команду для удаления записей из таблицы (одно слово):",
      answer: "DELETE"
    },
    {
      type: "radio",
      question: "5. Какой символ в запросе SELECT означает «выбрать все столбцы»?",
      options: [
        "&",
        "%",
        "#",
        "*"
      ],
      answer: 3
    }
  ];

  const quizContainer = document.getElementById('quiz-container');
  const submitBtn = document.getElementById('submit-btn');
  const resetBtn = document.getElementById('reset-btn');
  const resultBox = document.getElementById('result-box');

  // 2. Функция генерации интерфейса теста
  function renderQuiz() {
    quizContainer.innerHTML = '';
    resultBox.style.display = 'none';

    quizData.forEach((item, index) => {
      const card = document.createElement('div');
      card.className = 'question-card';
      card.id = `card-${index}`;

      const title = document.createElement('div');
      title.className = 'question-title';
      title.textContent = item.question;
      card.appendChild(title);

      if (item.type === 'radio') {
        item.options.forEach((option, optIndex) => {
          const label = document.createElement('label');
          label.className = 'option-label';

          const input = document.createElement('input');
          input.type = 'radio';
          input.name = `question-${index}`;
          input.value = optIndex;

          label.appendChild(input);
          label.appendChild(document.createTextNode(' ' + option));
          card.appendChild(label);
        });
      } else if (item.type === 'text') {
        const input = document.createElement('input');
        input.type = 'text';
        input.className = 'text-input';
        input.id = `text-input-${index}`;
        input.placeholder = 'Введите команду на английском...';
        card.appendChild(input);
      }

      const feedback = document.createElement('div');
      feedback.className = 'feedback';
      feedback.id = `feedback-${index}`;
      card.appendChild(feedback);

      quizContainer.appendChild(card);
    });
  }

  // 3. Обработка нажатия кнопки и проверка ответов
  function checkAnswers() {
    let score = 0;

    quizData.forEach((item, index) => {
      const card = document.getElementById(`card-${index}`);
      const feedback = document.getElementById(`feedback-${index}`);
      card.classList.remove('correct', 'incorrect');
      let isCorrect = false;

      if (item.type === 'radio') {
        const selected = document.querySelector(`input[name="question-${index}"]:checked`);
        if (selected && parseInt(selected.value) === item.answer) {
          isCorrect = true;
        }
      } else if (item.type === 'text') {
        const userInput = document.getElementById(`text-input-${index}`).value.trim().toUpperCase();
        if (userInput === item.answer) {
          isCorrect = true;
        }
      }

      if (isCorrect) {
        score++;
        card.classList.add('correct');
        feedback.textContent = '✓ Верно!';
        feedback.style.color = '#137333';
      } else {
        card.classList.add('incorrect');
        const rightText = item.type === 'radio' ? item.options[item.answer] : item.answer;
        feedback.textContent = `✗ Неверно. Правильный ответ: ${rightText}`;
        feedback.style.color = '#c5221f';
      }
    });

    const percentage = Math.round((score / quizData.length) * 100);
    resultBox.style.display = 'block';
    resultBox.style.backgroundColor = percentage >= 60 ? '#e6f4ea' : '#fce8e6';
    resultBox.style.color = percentage >= 60 ? '#137333' : '#c5221f';
    resultBox.textContent = `Ваш результат: ${score} из ${quizData.length} (${percentage}%)`;
  }

  // Назначение событий на кнопки
  submitBtn.addEventListener('click', checkAnswers);
  resetBtn.addEventListener('click', renderQuiz);

  // Запуск генерации при загрузке страницы
  renderQuiz();
</script>

</body>
</html>
