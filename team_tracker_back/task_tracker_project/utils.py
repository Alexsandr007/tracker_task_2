import smtplib
import os


def send_email(send_to_adress, send_to_name, template, subject):
    smtp_server = smtplib.SMTP_SSL(host='smtp.gmail.com', port=465)
    user = os.getenv('EMAIL_LOGIN')
    smtp_server.login(
        user=user, 
        password=os.getenv('EMAIL_PASSWORD')
    )

    for adress, name in zip(send_to_adress, send_to_name):
        body = "\r\n".join((
            "From: %s" % user,
            "To: %s" % adress,
            "Subject: %s" % subject,
            "",
            template % name
        ))
        smtp_server.sendmail(user, adress, body)

    smtp_server.quit()

def main():
    my_addr_list = ['']
    my_contact_list = ['ABC']
    my_template = 'Hello, %s! This is second test message.'

    send_email(my_addr_list, my_contact_list, my_template, 'Test')

if __name__ == "__main__":
    main()
