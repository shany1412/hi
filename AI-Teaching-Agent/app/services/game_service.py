"""Game Service - Generate interactive HTML5 games for educational purposes."""

from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.services.llm_service import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class GameService:
    """Service for generating interactive HTML5 educational games."""

    def __init__(self):
        """Initialize Game service."""
        self.settings = get_settings()
        self.llm_service = LLMService()
        logger.info("Game service initialized")

    def generate_game_html(
        self,
        knowledge_point: str,
        game_type: str = "quiz",
        question_count: int = 5,
    ) -> str:
        """
        Generate an interactive HTML5 game for a knowledge point.

        Args:
            knowledge_point: The topic/knowledge point for the game.
            game_type: Type of game (quiz, true_false, matching, flashcard).
            question_count: Number of questions to generate.

        Returns:
            Complete HTML file content.
        """
        logger.info(f"Generating {game_type} game for: {knowledge_point}")

        questions = self._generate_questions(knowledge_point, question_count, game_type)

        if game_type == "quiz":
            html_content = self._generate_quiz_html(knowledge_point, questions)
        elif game_type == "true_false":
            html_content = self._generate_true_false_html(knowledge_point, questions)
        elif game_type == "flashcard":
            html_content = self._generate_flashcard_html(knowledge_point, questions)
        else:
            html_content = self._generate_quiz_html(knowledge_point, questions)

        logger.info(f"Game HTML generated: {len(html_content)} chars")
        return html_content

    def _generate_questions(
        self,
        knowledge_point: str,
        count: int,
        game_type: str,
    ) -> List[Dict[str, Any]]:
        """Generate questions using LLM."""
        system_prompt = f"""你是一个出题专家。请为以下知识点生成{count}道题目。

知识点：{knowledge_point}
题目类型：{game_type}

题目类型说明：
- quiz: 选择题（4个选项）
- true_false: 判断题
- flashcard: 闪卡（问题和答案）

请返回JSON数组格式，每道题包含：
- question: 问题内容
- options: 选项数组（选择题用）
- answer: 正确答案
- explanation: 解释说明

只返回JSON数组，不要其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请为'{knowledge_point}'生成{count}道{game_type}类型的题目"},
        ]

        try:
            import json

            response = self.llm_service.chat_with_json(messages)
            if isinstance(response, list):
                return response[:count]
            return []
        except Exception as e:
            logger.error(f"Failed to generate questions: {e}")
            return self._get_default_questions(knowledge_point, count, game_type)

    def _generate_quiz_html(
        self,
        knowledge_point: str,
        questions: List[Dict[str, Any]],
    ) -> str:
        """Generate quiz game HTML."""
        questions_json = str(questions).replace("'", "\\'")

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>知识点测验 - {knowledge_point}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 700px;
            width: 100%;
        }}
        h1 {{
            text-align: center;
            color: #333;
            margin-bottom: 30px;
            font-size: 28px;
        }}
        .question-card {{
            display: none;
        }}
        .question-card.active {{
            display: block;
        }}
        .question-text {{
            font-size: 20px;
            color: #333;
            margin-bottom: 25px;
            line-height: 1.6;
        }}
        .options {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        .option {{
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
            font-size: 16px;
        }}
        .option:hover {{
            border-color: #667eea;
            background: #f5f5ff;
        }}
        .option.selected {{
            border-color: #667eea;
            background: #e8ebff;
        }}
        .option.correct {{
            border-color: #4caf50;
            background: #e8f5e9;
        }}
        .option.wrong {{
            border-color: #f44336;
            background: #ffebee;
        }}
        .btn {{
            display: block;
            width: 100%;
            padding: 15px;
            margin-top: 25px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 18px;
            cursor: pointer;
            transition: transform 0.2s;
        }}
        .btn:hover {{
            transform: translateY(-2px);
        }}
        .btn:disabled {{
            background: #ccc;
            cursor: not-allowed;
        }}
        .progress {{
            text-align: center;
            color: #666;
            margin-bottom: 20px;
            font-size: 14px;
        }}
        .result {{
            text-align: center;
            display: none;
        }}
        .result.show {{
            display: block;
        }}
        .score {{
            font-size: 48px;
            font-weight: bold;
            color: #667eea;
            margin: 20px 0;
        }}
        .score-text {{
            font-size: 20px;
            color: #666;
            margin-bottom: 30px;
        }}
        .explanation {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            text-align: left;
            display: none;
        }}
        .explanation.show {{
            display: block;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{knowledge_point} - 知识测验</h1>
        <div class="progress" id="progress"></div>
        
        <div id="quiz-container">
        </div>
        
        <div class="result" id="result">
            <div class="score" id="score">0</div>
            <div class="score-text" id="score-text">您的得分</div>
            <button class="btn" onclick="restartGame()">再玩一次</button>
        </div>
    </div>

    <script>
        const questions = {questions_json};
        let currentQuestion = 0;
        let score = 0;
        let answered = false;

        function initQuiz() {{
            currentQuestion = 0;
            score = 0;
            showQuestion();
        }}

        function showQuestion() {{
            const container = document.getElementById('quiz-container');
            const q = questions[currentQuestion];
            answered = false;
            
            let optionsHtml = q.options.map((opt, idx) => 
                `<div class="option" onclick="selectOption(${{idx}})">${{opt}}</div>`
            ).join('');

            container.innerHTML = `
                <div class="question-card active">
                    <div class="question-text">${{currentQuestion + 1}}. ${{q.question}}</div>
                    <div class="options">${{optionsHtml}}</div>
                    <button class="btn" id="next-btn" onclick="nextQuestion()" disabled>下一题</button>
                    <div class="explanation" id="explanation">${{q.explanation}}</div>
                </div>
            `;
            
            document.getElementById('progress').textContent = 
                `题目 ${{currentQuestion + 1}} / ${{questions.length}}`;
        }}

        function selectOption(idx) {{
            if (answered) return;
            
            const options = document.querySelectorAll('.option');
            const q = questions[currentQuestion];
            
            options.forEach((opt, i) => {{
                opt.classList.remove('selected');
                if (i === idx) {{
                    opt.classList.add('selected');
                }}
            }});
            
            const isCorrect = idx === q.answer;
            if (isCorrect) {{
                score++;
                options[idx].classList.add('correct');
            }} else {{
                options[idx].classList.add('wrong');
                options[q.answer].classList.add('correct');
            }}
            
            answered = true;
            document.getElementById('next-btn').disabled = false;
            document.getElementById('explanation').classList.add('show');
        }}

        function nextQuestion() {{
            currentQuestion++;
            if (currentQuestion < questions.length) {{
                showQuestion();
            }} else {{
                showResult();
            }}
        }}

        function showResult() {{
            document.getElementById('quiz-container').innerHTML = '';
            document.getElementById('progress').textContent = '';
            document.getElementById('result').classList.add('show');
            document.getElementById('score').textContent = 
                `${{score}} / ${{questions.length}}`;
            document.getElementById('score-text').textContent = 
                score >= questions.length * 0.8 ? '太棒了！' : 
                score >= questions.length * 0.6 ? '不错哦！' : '继续加油！';
        }}

        function restartGame() {{
            document.getElementById('result').classList.remove('show');
            initQuiz();
        }}

        initQuiz();
    </script>
</body>
</html>"""
        return html

    def _generate_true_false_html(
        self,
        knowledge_point: str,
        questions: List[Dict[str, Any]],
    ) -> str:
        """Generate true/false game HTML."""
        questions_json = str(questions).replace("'", "\\'")

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>判断题练习 - {knowledge_point}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }}
        h1 {{ text-align: center; color: #333; margin-bottom: 30px; }}
        .question-card {{ display: none; }}
        .question-card.active {{ display: block; }}
        .question-text {{ font-size: 20px; color: #333; margin-bottom: 25px; line-height: 1.6; }}
        .options {{ display: flex; gap: 15px; justify-content: center; }}
        .option {{
            flex: 1;
            padding: 20px;
            border: 3px solid #e0e0e0;
            border-radius: 15px;
            cursor: pointer;
            text-align: center;
            font-size: 22px;
            font-weight: bold;
            transition: all 0.3s;
        }}
        .option:hover {{ transform: scale(1.05); }}
        .option.correct {{ border-color: #4caf50; background: #e8f5e9; color: #4caf50; }}
        .option.wrong {{ border-color: #f44336; background: #ffebee; color: #f44336; }}
        .btn {{
            display: block;
            width: 100%;
            padding: 15px;
            margin-top: 25px;
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 18px;
            cursor: pointer;
        }}
        .btn:disabled {{ background: #ccc; cursor: not-allowed; }}
        .progress {{ text-align: center; color: #666; margin-bottom: 20px; }}
        .result {{ text-align: center; display: none; }}
        .result.show {{ display: block; }}
        .score {{ font-size: 48px; font-weight: bold; color: #11998e; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{knowledge_point} - 判断题</h1>
        <div class="progress" id="progress"></div>
        <div id="quiz-container"></div>
        <div class="result" id="result">
            <div class="score" id="score">0</div>
            <button class="btn" onclick="restartGame()">再玩一次</button>
        </div>
    </div>
    <script>
        const questions = {questions_json};
        let currentQuestion = 0;
        let score = 0;

        function initQuiz() {{
            currentQuestion = 0;
            score = 0;
            showQuestion();
        }}

        function showQuestion() {{
            const container = document.getElementById('quiz-container');
            const q = questions[currentQuestion];
            container.innerHTML = `
                <div class="question-card active">
                    <div class="question-text">${{currentQuestion + 1}}. ${{q.question}}</div>
                    <div class="options">
                        <div class="option" onclick="selectOption(true)">√ 正确</div>
                        <div class="option" onclick="selectOption(false)">× 错误</div>
                    </div>
                    <button class="btn" id="next-btn" onclick="nextQuestion()" disabled>下一题</button>
                </div>
            `;
            document.getElementById('progress').textContent = `题目 ${{currentQuestion + 1}} / ${{questions.length}}`;
        }}

        function selectOption(userAnswer) {{
            const q = questions[currentQuestion];
            const isCorrect = userAnswer === q.answer;
            const options = document.querySelectorAll('.option');
            
            if (isCorrect) {{
                score++;
                options[userAnswer ? 0 : 1].classList.add('correct');
            }} else {{
                options[userAnswer ? 0 : 1].classList.add('wrong');
                options[q.answer ? 0 : 1].classList.add('correct');
            }}
            
            document.getElementById('next-btn').disabled = false;
        }}

        function nextQuestion() {{
            currentQuestion++;
            if (currentQuestion < questions.length) {{
                showQuestion();
            }} else {{
                document.getElementById('quiz-container').innerHTML = '';
                document.getElementById('result').classList.add('show');
                document.getElementById('score').textContent = `${{score}} / ${{questions.length}}`;
            }}
        }}

        function restartGame() {{
            document.getElementById('result').classList.remove('show');
            initQuiz();
        }}

        initQuiz();
    </script>
</body>
</html>"""
        return html

    def _generate_flashcard_html(
        self,
        knowledge_point: str,
        questions: List[Dict[str, Any]],
    ) -> str:
        """Generate flashcard game HTML."""
        cards_json = str(questions).replace("'", "\\'")

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>闪卡学习 - {knowledge_point}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
            text-align: center;
        }}
        h1 {{ color: #333; margin-bottom: 30px; }}
        .card {{
            perspective: 1000px;
            height: 300px;
            cursor: pointer;
            margin: 20px 0;
        }}
        .card-inner {{
            position: relative;
            width: 100%;
            height: 100%;
            transition: transform 0.6s;
            transform-style: preserve-3d;
        }}
        .card.flipped .card-inner {{
            transform: rotateY(180deg);
        }}
        .card-front, .card-back {{
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 15px;
            padding: 30px;
            font-size: 22px;
            line-height: 1.6;
        }}
        .card-front {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }}
        .card-back {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            transform: rotateY(180deg);
        }}
        .controls {{ display: flex; gap: 15px; justify-content: center; margin-top: 20px; }}
        .btn {{
            padding: 12px 30px;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }}
        .btn:hover {{ transform: scale(1.05); }}
        .btn-prev {{ background: #e0e0e0; color: #333; }}
        .btn-next {{ background: #667eea; color: white; }}
        .progress {{ color: #666; margin-bottom: 15px; }}
        .hint {{ color: #999; font-size: 14px; margin-top: 15px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{knowledge_point} - 闪卡学习</h1>
        <div class="progress" id="progress"></div>
        
        <div class="card" id="card" onclick="flipCard()">
            <div class="card-inner">
                <div class="card-front" id="card-front"></div>
                <div class="card-back" id="card-back"></div>
            </div>
        </div>
        
        <div class="controls">
            <button class="btn btn-prev" onclick="prevCard()">← 上一张</button>
            <button class="btn btn-next" onclick="nextCard()">下一张 →</button>
        </div>
        
        <p class="hint">点击卡片查看答案</p>
    </div>
    <script>
        const cards = {cards_json};
        let currentCard = 0;

        function showCard() {{
            const card = cards[currentCard];
            document.getElementById('card-front').textContent = card.question;
            document.getElementById('card-back').textContent = card.answer || card.explanation;
            document.getElementById('card').classList.remove('flipped');
            document.getElementById('progress').textContent = `卡片 ${{currentCard + 1}} / ${{cards.length}}`;
        }}

        function flipCard() {{
            document.getElementById('card').classList.toggle('flipped');
        }}

        function prevCard() {{
            if (currentCard > 0) {{
                currentCard--;
                showCard();
            }}
        }}

        function nextCard() {{
            if (currentCard < cards.length - 1) {{
                currentCard++;
                showCard();
            }}
        }}

        showCard();
    </script>
</body>
</html>"""
        return html

    def _get_default_questions(
        self,
        knowledge_point: str,
        count: int,
        game_type: str,
    ) -> List[Dict[str, Any]]:
        """Get default questions when LLM fails."""
        if game_type == "quiz":
            return [
                {
                    "question": f"关于{knowledge_point}，下列说法正确的是？",
                    "options": ["选项A", "选项B", "选项C", "选项D"],
                    "answer": 0,
                    "explanation": f"这是关于{knowledge_point}的正确答案解析",
                }
            ] * count
        elif game_type == "true_false":
            return [
                {
                    "question": f"{knowledge_point}是一个重要的概念。",
                    "answer": True,
                    "explanation": f"{knowledge_point}确实是重要概念",
                }
            ] * count
        else:
            return [
                {
                    "question": f"什么是{knowledge_point}？",
                    "answer": f"{knowledge_point}是指...",
                }
            ] * count

    def save_game(self, html_content: str, filename: str) -> str:
        """
        Save game HTML to file.

        Args:
            html_content: HTML content to save.
            filename: Output filename.

        Returns:
            Path to saved file.
        """
        from pathlib import Path

        output_dir = Path(self.settings.DATA_DIR) / "games"
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / filename
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        logger.info(f"Game saved to: {output_path}")
        return str(output_path)