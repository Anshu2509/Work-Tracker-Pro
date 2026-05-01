import smtplib
try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    # Use the same email and password from your app.py
    server.login('anshu14725836@gmail.com', 'ouxm dmcz xstc socg')
    print("Success: Connection and Login working!")
    server.quit()
except Exception as e:
    print(f"Failure: {e}")