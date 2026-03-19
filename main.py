from flask import Flask, request, jsonify
import random

app = Flask(__name__)


def simulate_frame(rng, skill, is_last_frame):
    # First roll
    strike_chance = 0.1 + 0.7 * skill

    if rng.random() < strike_chance:
        roll1 = 10
    else:
        avg_first = 3 + 6 * skill
        roll1 = int(round(rng.gauss(avg_first, 2)))
        if roll1 < 0:
            roll1 = 0
        if roll1 > 9:
            roll1 = 9

    # Frames 1-9
    if not is_last_frame:
        if roll1 == 10:
            return {
                "roll1": roll1
            }

        pins_left = 10 - roll1
        spare_chance = 0.2 + 0.7 * skill

        if rng.random() < spare_chance:
            roll2 = pins_left
        else:
            avg_second = pins_left * (0.3 + 0.5 * skill)
            roll2 = int(round(rng.gauss(avg_second, 1.5)))
            if roll2 < 0:
                roll2 = 0
            if roll2 > pins_left:
                roll2 = pins_left

        return {
            "roll1": roll1,
            "roll2": roll2
        }

    # 10th frame
    else:
        if roll1 == 10:
            roll2 = rng.randint(0, 10)

            if roll2 == 10:
                roll3 = rng.randint(0, 10)
            else:
                pins_left = 10 - roll2
                roll3 = rng.randint(0, pins_left)

            return {
                "roll1": roll1,
                "roll2": roll2,
                "roll3": roll3
            }

        pins_left = 10 - roll1
        spare_chance = 0.2 + 0.7 * skill

        if rng.random() < spare_chance:
            roll2 = pins_left
        else:
            avg_second = pins_left * (0.3 + 0.5 * skill)
            roll2 = int(round(rng.gauss(avg_second, 1.5)))
            if roll2 < 0:
                roll2 = 0
            if roll2 > pins_left:
                roll2 = pins_left

        if roll1 + roll2 == 10:
            roll3 = rng.randint(0, 10)
            return {
                "roll1": roll1,
                "roll2": roll2,
                "roll3": roll3
            }

        return {
            "roll1": roll1,
            "roll2": roll2
        }


def simulate_game(rng, skill):
    frames = []

    # Frames 1-9
    for i in range(9):
        frame = simulate_frame(rng, skill, False)

        rolls = [frame["roll1"]]
        if "roll2" in frame:
            rolls.append(frame["roll2"])

        frames.append({
            "frame_number": i + 1,
            "rolls": rolls
        })

    # 10th frame
    frame10 = simulate_frame(rng, skill, True)
    rolls10 = [frame10["roll1"]]

    if "roll2" in frame10:
        rolls10.append(frame10["roll2"])
    if "roll3" in frame10:
        rolls10.append(frame10["roll3"])

    frames.append({
        "frame_number": 10,
        "rolls": rolls10
    })

    return frames


def score_game(frames):
    all_rolls = []
    for frame in frames:
        for roll in frame["rolls"]:
            all_rolls.append(roll)

    scored_frames = []
    roll_index = 0
    cumulative_score = 0

    for frame_number in range(1, 11):
        if frame_number < 10:
            if all_rolls[roll_index] == 10:
                frame_score = 10 + all_rolls[roll_index + 1] + all_rolls[roll_index + 2]
                frame_rolls = [10]
                roll_index += 1
            else:
                first = all_rolls[roll_index]
                second = all_rolls[roll_index + 1]

                if first + second == 10:
                    frame_score = 10 + all_rolls[roll_index + 2]
                else:
                    frame_score = first + second

                frame_rolls = [first, second]
                roll_index += 2
        else:
            frame_rolls = frames[9]["rolls"]
            frame_score = sum(frame_rolls)

        cumulative_score += frame_score

        scored_frames.append({
            "frame_number": frame_number,
            "rolls": frame_rolls,
            "frame_score": frame_score,
            "cumulative_score": cumulative_score
        })

    return scored_frames, cumulative_score


def format_rolls(rolls, frame_number):
    # Frames 1-9
    if frame_number < 10:
        if len(rolls) == 1 and rolls[0] == 10:
            return "X"

        if len(rolls) == 2:
            first = "-" if rolls[0] == 0 else str(rolls[0])
            if rolls[0] + rolls[1] == 10:
                second = "/"
            else:
                second = str(rolls[1])
            return first + " " + second

    # Frame 10
    symbols = []

    for i in range(len(rolls)):
        roll = rolls[i]

        if roll == 10:
            symbols.append("X")
        else:
            if i > 0 and rolls[i - 1] != 10 and rolls[i - 1] + roll == 10:
                symbols.append("/")
            else:
                if roll == 0:
                    symbols.append("-")
                else:
                    symbols.append(str(roll))

    return " ".join(symbols)


def make_viz_html(frames, total_score):
    rows = ""

    for frame in frames:
        frame_number = frame["frame_number"]
        rolls = frame["rolls"]
        frame_score = frame["frame_score"]
        cumulative_score = frame["cumulative_score"]

        display_rolls = format_rolls(rolls, frame_number)

        rows += f"""
        <tr>
            <td>{frame_number}</td>
            <td class="rolls">{display_rolls}</td>
            <td>{frame_score}</td>
            <td>{cumulative_score}</td>
        </tr>
        """

    html = f"""
    <html>
    <head>
        <title>Bowling Visualizer</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 40px;
                background-color: #eef2f7;
            }}
            h1 {{
                color: #222;
            }}
            .score-box {{
                background-color: #ffffff;
                padding: 25px;
                border-radius: 10px;
                max-width: 800px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin-top: 20px;
            }}
            th, td {{
                border: 1px solid #ccc;
                padding: 10px;
                text-align: center;
            }}
            .rolls {{
                font-family: monospace;
                font-weight: bold;
                letter-spacing: 2px;
            }}
            th {{
                background-color: #eaeaea;
            }}
            .total {{
                margin-top: 20px;
                font-size: 22px;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="score-box">
            <h1>Bowling Game Visualizer</h1>
            <table>
                <tr>
                    <th>Frame</th>
                    <th>Rolls</th>
                    <th>Frame Score</th>
                    <th>Cumulative Score</th>
                </tr>
                {rows}
            </table>
            <div class="total">Total Score: {total_score}</div>
        </div>
    </body>
    </html>
    """

    return html


@app.route("/")
def home():
    return "Bowling Simulation Engine is running."


@app.route("/simulate")
def simulate():
    mode = request.args.get("mode")
    skill_str = request.args.get("skill")
    seed_str = request.args.get("seed")
    is_last_frame_str = request.args.get("isLastFrame")

    if mode is None or skill_str is None or seed_str is None:
        return jsonify({"error": "Missing required parameters"}), 400

    try:
        skill = float(skill_str)
        seed = int(seed_str)
    except:
        return jsonify({"error": "skill must be float and seed must be integer"}), 400

    if skill < 0 or skill > 1:
        return jsonify({"error": "skill must be between 0 and 1"}), 400

    rng = random.Random(seed)

    if mode == "frame":
        if is_last_frame_str is None:
            return jsonify({"error": "frame mode requires isLastFrame"}), 400

        if is_last_frame_str not in ["0", "1"]:
            return jsonify({"error": "isLastFrame must be 0 or 1"}), 400

        is_last_frame = (is_last_frame_str == "1")
        frame = simulate_frame(rng, skill, is_last_frame)

        response = {
            "skill": skill,
            "seed": seed,
            "is_last_frame": is_last_frame,
            "roll1": frame["roll1"]
        }

        if "roll2" in frame:
            response["roll2"] = frame["roll2"]
        if "roll3" in frame:
            response["roll3"] = frame["roll3"]

        return jsonify(response)

    elif mode == "game":
        frames = simulate_game(rng, skill)
        scored_frames, total_score = score_game(frames)

        response = {
            "skill": skill,
            "seed": seed,
            "total_score": total_score,
            "frames": scored_frames
        }

        return jsonify(response)

    elif mode == "viz":
        frames = simulate_game(rng, skill)
        scored_frames, total_score = score_game(frames)
        return make_viz_html(scored_frames, total_score)

    else:
        return jsonify({"error": "mode must be frame, game, or viz"}), 400


if __name__ == "__main__":
    app.run(debug=True)