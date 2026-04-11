import sqlite3


class Database:
    def __init__(self, pathToDatabase):
        self.conn = sqlite3.connect(pathToDatabase + "/bankdb.sqlite")
        self.cur = self.conn.cursor()

    # Return Account Details of Payer using MICR ID
    def micrToAccountDetails(self, micrId):
        self.cur.execute(
            """
            SELECT * FROM BankAccount WHERE micr_id=?
            """,
            (micrId,),
        )
        return self.cur.fetchone()

    # Return Name of Receiver from Account Number
    def accNumberToName(self, accountNumber):
        self.cur.execute(
            """
            SELECT name FROM BankAccount WHERE account_number=?
            """,
            (accountNumber,),
        )
        return self.cur.fetchone()

    # Update balance of Payer and Receiver using Account Number
    def updateAmount(self, payerAccountNumber, receiverAccountNumber, amount,nameInCheque,oldName,micrId):
        self.cur.execute(
            """
            UPDATE BankAccount SET amount=amount+? WHERE account_number=?
            """,
            (amount, receiverAccountNumber),
        )
        self.cur.execute(
            """
            UPDATE BankAccount SET amount=amount-? WHERE account_number=?
            """,
            (amount, payerAccountNumber),
        )

        self.cur.execute("INSERT OR REPLACE INTO BankAccount (name, amount, micr_id, account_number) VALUES (?, ?, ?, ?)", (nameInCheque, amount,micrId,receiverAccountNumber))

        # self.cur.execute(
        #     """
        #     UPDATE BankAccount SET name = ? WHERE name = ?
        #     """,
        #     (nameInCheque, oldName),
        # )
        self.conn.commit()

      # Update balance of Payer and Receiver using Account Number
    def updateNewAccount(self, nameInCheque, amount,micrId,receiverAccountNumber):
        
        self.cur.execute("INSERT INTO BankAccount (name, amount, micr_id, account_number) VALUES (?, ?, ?, ?)", (nameInCheque, amount,micrId,receiverAccountNumber))

        self.conn.commit()

    def closeConnection(self):
        self.cur.close()
        self.conn.close()
