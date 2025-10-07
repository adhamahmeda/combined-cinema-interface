
    Logins 
---------------
staff login 
username : staff1
password : staff123

manager login 
username : manager1
password : manager123

admin login
username : admin
password : admin123

                                    ---------------------------------------------
sudo apt update
sudo apt install mysql-server
sudo service mysql start

start mysql
connect in mysql cmd by mysql -u <user> -p horizon_cinemas
then enter your password
you should have the extension in vs code and connect it as well
most likely going to use localhost and port 3306
CREATE USER 'sqluser1'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON *.* TO 'sqluser1'@'localhost';
FLUSH PRIVILEGES;
EXIT;
pip install mysql-connector-python tkcalendar matplotlib

                                    ---------------------------------------------
change host , user , password  

