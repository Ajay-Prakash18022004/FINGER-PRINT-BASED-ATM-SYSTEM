from flask import Flask, render_template, request, redirect, url_for, session
import pymysql
from datetime import datetime
import os  # <- Needed for folder check

app = Flask(__name__)
app.secret_key = 'welcome'

# Initialize global username
uname = ""


# ===== ROOT ROUTE =====
@app.route("/")
def home():
    return render_template("index.html", msg="")


# ===== INDEX ROUTE =====
@app.route('/index', methods=['GET', 'POST'])
def index():
    return render_template('index.html', msg='')


# ===== LOGIN PAGE =====
@app.route('/Login', methods=['GET', 'POST'])
def Login():
    return render_template('Login.html', msg='')


# ===== SIGNUP PAGE =====
@app.route('/Signup', methods=['GET', 'POST'])
def Signup():
    return render_template('Signup.html', msg='')


# ===== DEPOSIT PAGE =====
@app.route('/Deposit', methods=['GET', 'POST'])
def Deposit():
    global uname
    output = f'<tr><td><font size="3" color="black">Username</td>' \
             f'<td><input type="text" name="t1" size="20" value="{uname}" readonly/></td></tr>'
    return render_template('Deposit.html', msg1=output)


# ===== WITHDRAW PAGE =====
@app.route('/Withdraw', methods=['GET', 'POST'])
def Withdraw():
    global uname
    output = f'<tr><td><font size="3" color="black">Username</td>' \
             f'<td><input type="text" name="t1" size="20" value="{uname}" readonly/></td></tr>'
    return render_template('Withdraw.html', msg1=output)


# ===== VIEW BALANCE =====
@app.route('/ViewBalance', methods=['GET', 'POST'])
def ViewBalance():
    global uname
    font = "<font size='3' color='black'>"
    output = ""
    con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM transaction WHERE username=%s ORDER BY transaction_date DESC", (uname,))
        rows = cur.fetchall()
        for row in rows:
            output += f"<tr><td>{font}{row[0]}</font></td>"
            output += f"<td>{font}{row[1]}</font></td>"
            output += f"<td>{font}{row[2]}</font></td>"
            output += f"<td>{font}{row[3]}</font></td>"
            output += f"<td>{font}{row[4]}</font></td>"
    return render_template('ViewBalance.html', msg=output)


# ===== LOGIN ACTION =====
@app.route('/LoginAction', methods=['POST'])
def LoginAction():
    global uname
    user = request.form['t1']
    password = request.form['t2']
    data = request.files['t3'].read()
    index = 0
    con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM users")
        rows = cur.fetchall()
        for row in rows:
            if row[0] == user and password == row[1]:
                # Read fingerprint image
                try:
                    with open(f"static/users/{user}.png", "rb") as in_file:
                        avail_data = in_file.read()
                    if avail_data == data:
                        index = 1
                        uname = user
                        break
                except FileNotFoundError:
                    index = 0
    if index == 0:
        return render_template('Login.html', msg="Invalid login details")
    else:
        return render_template('UserScreen.html', msg=f"Welcome {uname}")


# ===== HELPER: Get Latest Balance =====
def getAmount(user):
    amount = 0
    con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute(
            "SELECT total_balance FROM transaction WHERE username=%s ORDER BY transaction_date DESC LIMIT 1", (user,))
        row = cur.fetchone()
        if row:
            amount = float(row[0])
    return amount


# ===== WITHDRAW ACTION =====
@app.route('/WithdrawAction', methods=['POST'])
def WithdrawAction():
    user = request.form['t1']
    amount = float(request.form['t2'])
    total = getAmount(user)
    status = "Error in withdrawing amount"
    if total >= amount:
        total -= amount
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        query = "INSERT INTO transaction(username, transaction_amount, transaction_type, transaction_date, total_balance) " \
                "VALUES(%s, %s, %s, %s, %s)"
        con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute(query, (user, str(amount), 'Withdrawal', timestamp, str(total)))
            con.commit()
            if cur.rowcount == 1:
                status = "Withdrawal Successful"
    else:
        status = "Insufficient Funds"
    return render_template('UserScreen.html', msg=status)


# ===== DEPOSIT ACTION =====
@app.route('/DepositAction', methods=['POST'])
def DepositAction():
    user = request.form['t1']
    amount = float(request.form['t2'])
    total = getAmount(user)
    total += amount
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
    with con:
        cur = con.cursor()
        query = "INSERT INTO transaction(username, transaction_amount, transaction_type, transaction_date, total_balance) " \
                "VALUES(%s, %s, %s, %s, %s)"
        cur.execute(query, (user, str(amount), 'Deposit', timestamp, str(total)))
        con.commit()
        status = "Deposit Successful" if cur.rowcount == 1 else "Error in Deposit"
    return render_template('UserScreen.html', msg=status)


# ===== SIGNUP ACTION =====
@app.route('/SignupAction', methods=['POST'])
def SignupAction():
    user = request.form['t1']
    password = request.form['t2']
    phone = request.form['t3']
    email = request.form['t4']
    address = request.form['t5']
    gender = request.form['t6']
    data = request.files['t7'].read()
    status = "none"
    con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s", (user,))
        if cur.fetchone():
            status = f"{user} Username already exists"

    if status == "none":
        con = pymysql.connect(host='localhost', port=3306, user='root', password='root', database='atm', charset='utf8')
        with con:
            cur = con.cursor()
            query = "INSERT INTO users(username,password,contact_no,emailid,address,gender) VALUES(%s,%s,%s,%s,%s,%s)"
            cur.execute(query, (user, password, phone, email, address, gender))
            con.commit()
            if cur.rowcount == 1:
                # ===== FIX: Ensure folder exists =====
                os.makedirs("static/users", exist_ok=True)
                # Save fingerprint image
                with open(f"static/users/{user}.png", "wb") as out_file:
                    out_file.write(data)
                status = "Signup process completed"
    return render_template('Signup.html', msg=status)


# ===== LOGOUT =====
@app.route('/Logout')
def Logout():
    global uname
    uname = ""
    return render_template('index.html', msg='Logged out successfully')


# ===== RUN APP =====
if __name__ == '__main__':
    # Use host="localhost" to access via localhost
    app.run(host="localhost", port=5000, debug=True)
