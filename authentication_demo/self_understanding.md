<!-- config file -->

<!-- so config file is basically configure my app like env varibales, path for my project
where creare a one class and configure the database url and jwt token relaed those are fallbacks is somehow env varibales doesnot load
and in settingconfigdict assign the project path for env and econding
and this setting object I will use in enitre module where I needed -->

<!-- database file -->

<!-- databaase file is database connection file where define the database connection using dburl, sqlalchemy. sqlalchemy is orm to help us to accesss databse using python class and object without perform sql query.
session maker provide a database session to perform operation. using create engine create a SQLAlchemy's Engine (the connection interface + internal connection pool)
base is declarativebase is base to tell our further code class to create model based on this base object stricly follow this rule.
at the end getdb cretae provide localsession using yield which basically provide single local session one by one. did not create a multiple session whhich is enhance perfomace our db
this basically yeild concept -->

<!-- main file -->

<!-- this main is entry point of the project.
here tables are created uisng base object which created in databse file and bind the engine which is connection interpool.
before that first database created from database file and all setup will do
initialize the fast api
and include the api router in app whhich instance of fastapi
amd some helath routes -->

<!-- models and schemas files -->

<!-- schema is basically database structure of tables, how we can initilaize the table like how many fields are there, which type of fields, initialy values, primary key, relationship of table with other tables
model are basically define our request response fied model.
striclly this are fields and type of fields need to get and send in reuqest response of api so we dont need to write same code in multiple file we here use code reusable concept -->

<!-- util file and dependency file-->

<!-- util file define commong utility which is used commonly everywhere like token related, password related

dependency file dependency injection to check my user is login or not
is basically work as a middleware which is used in before execute API execution further -->

<!-- routers file -->

<!-- router file is define th endpoint and routes for specific routes and import it in main file and import the business logic from the service file
this file works as a http layer which validate request response and also other small opertion also
init routes file configure the base route prefix of all routes -->

<!-- service files -->

<!-- services file we write ther business logic as per our requirement
and import this in other files -->
