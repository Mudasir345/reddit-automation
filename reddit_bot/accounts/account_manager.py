"""
Gmail and Reddit accounts management for Reddit Bot
Adapted from Google Review Bot approach
"""
from pathlib import Path

class AccountManager:
    def __init__(self):
        """Setup accounts file paths and sessions directory"""
        self.gmail_accounts_file = Path("reddit_bot/accounts/gmail_accounts.txt")
        self.reddit_accounts_file = Path("reddit_bot/accounts/reddit_accounts.txt")
        self.sessions_dir = Path("reddit_bot/sessions")
        self.sessions_dir.mkdir(exist_ok=True)

    def load_accounts(self):
        """Read gmail_accounts.txt, return list of {email, password} dicts"""
        accounts = []

        if not self.gmail_accounts_file.exists():
            print("❌ reddit_bot/accounts/gmail_accounts.txt not found!")
            return accounts

        with open(self.gmail_accounts_file, 'r') as f:
            for line in f:
                line = line.strip()
                if ':' in line:
                    email, password = line.split(':', 1)
                    accounts.append({
                        'email': email.strip(),
                        'password': password.strip()
                    })

        return accounts

    def load_reddit_accounts(self):
        """Read reddit_accounts.txt file"""
        accounts = []

        if not self.reddit_accounts_file.exists():
            print("❌ reddit_bot/accounts/reddit_accounts.txt not found!")
            return accounts

        with open(self.reddit_accounts_file, 'r') as f:
            for line in f:
                line = line.strip()
                if ':' in line:
                    email, reddit_password = line.split(':', 1)
                    accounts.append({
                        'email': email.strip(),
                        'reddit_password': reddit_password.strip()
                    })

        return accounts

    def check_session_status(self, email):
        """Check if Gmail session file exists"""
        safe_email = email.replace('@', '_at_').replace('.', '_dot_')
        session_file = self.sessions_dir / f"{safe_email}.session"
        return "🟢 Logged In" if session_file.exists() else "🔴 Not Logged In"

    def check_reddit_session_status(self, email):
        """Check Reddit session file exists"""
        safe_email = email.replace('@', '_at_').replace('.', '_dot_')
        reddit_session_file = self.sessions_dir / f"reddit_{safe_email}.session"
        return "🟢 Logged In" if reddit_session_file.exists() else "🔴 Not Logged In"

    def show_accounts_with_status(self):
        """Display accounts with 🟢/🔴 status"""
        accounts = self.load_accounts()

        # Separate accounts by login status
        logged_in_accounts = []
        logged_out_accounts = []

        for account in accounts:
            email = account['email']
            session_status = self.check_session_status(email)
            if "🟢 Logged In" in session_status:
                logged_in_accounts.append(account)
            else:
                logged_out_accounts.append(account)

        print("\n" + "=" * 60)
        print("📧 GMAIL ACCOUNTS STATUS")
        print("=" * 60)

        # Show logged in accounts first
        if logged_in_accounts:
            print(f"\n✅ LOGGED IN ACCOUNTS ({len(logged_in_accounts)} accounts):")
            print("-" * 40)
            for i, account in enumerate(logged_in_accounts):
                email = account['email']
                print(f"{i+1}. {email} - 🟢 Logged In")

        # Show logged out accounts
        if logged_out_accounts:
            print(f"\n❌ LOGGED OUT ACCOUNTS ({len(logged_out_accounts)} accounts):")
            print("-" * 40)
            start_index = len(logged_in_accounts)
            for i, account in enumerate(logged_out_accounts):
                email = account['email']
                print(f"{start_index + i + 1}. {email} - 🔴 Not Logged In")

        # Summary
        print(f"\n📊 SUMMARY:")
        print(f"   🟢 Logged In: {len(logged_in_accounts)}")
        print(f"   🔴 Logged Out: {len(logged_out_accounts)}")
        print(f"   📧 Total: {len(accounts)}")
        print("=" * 60)

        return accounts

    def show_combined_status(self):
        """Show Gmail + Reddit status together"""
        gmail_accounts = self.load_accounts()
        reddit_accounts = self.load_reddit_accounts()

        # Create combined account info
        combined_accounts = []
        for gmail_account in gmail_accounts:
            email = gmail_account['email']

            # Find matching Reddit account
            reddit_account = None
            for reddit_acc in reddit_accounts:
                if reddit_acc['email'] == email:
                    reddit_account = reddit_acc
                    break

            combined_accounts.append({
                'email': email,
                'gmail_password': gmail_account['password'],
                'reddit_password': reddit_account['reddit_password'] if reddit_account else None,
                'gmail_status': self.check_session_status(email),
                'reddit_status': self.check_reddit_session_status(email)
            })

        print("\n" + "=" * 60)
        print("📧 COMBINED ACCOUNTS STATUS")
        print("=" * 60)

        # Count statuses
        gmail_logged_in = 0
        reddit_logged_in = 0

        for account in combined_accounts:
            email = account['email']
            gmail_status = account['gmail_status']
            reddit_status = account['reddit_status']

            if "🟢 Logged In" in gmail_status:
                gmail_logged_in += 1
            if "🟢 Logged In" in reddit_status:
                reddit_logged_in += 1

            print(f"\nEmail: {email}")
            print(f"├── Gmail: {gmail_status}")
            print(f"└── Reddit: {reddit_status}")

        # Summary
        print(f"\n📊 SUMMARY:")
        print(f"   🟢 Gmail Logged In: {gmail_logged_in}")
        print(f"   🟢 Reddit Logged In: {reddit_logged_in}")
        print(f"   📧 Total Accounts: {len(combined_accounts)}")
        print("=" * 60)

        return combined_accounts

    def select_account_with_reddit(self, accounts=None):
        """Account selection with Reddit info"""
        if accounts is None:
            accounts = self.show_combined_status()

        if not accounts:
            print("❌ No accounts available!")
            return None

        try:
            choice = int(input("\nSelect account number: ")) - 1
            if 0 <= choice < len(accounts):
                return accounts[choice]
            else:
                print("❌ Invalid selection!")
                return None
        except ValueError:
            print("❌ Please enter a valid number!")
            return None
        except KeyboardInterrupt:
            print("\n❌ Selection cancelled by user")
            return None

    def select_account(self, accounts):
        """User input for account selection"""
        if not accounts:
            print("❌ No accounts available!")
            return None

        try:
            choice = int(input("\nSelect account number: ")) - 1
            if 0 <= choice < len(accounts):
                return accounts[choice]
            else:
                print("❌ Invalid selection!")
                return None
        except ValueError:
            print("❌ Please enter a valid number!")
            return None
        except KeyboardInterrupt:
            print("\n❌ Selection cancelled by user")
            return None
