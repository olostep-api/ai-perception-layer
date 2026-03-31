from setuptools import setup, find_packages

setup(
    name="olostep-web-perception-agent",
    version="0.1.0",
    description="Olostep web perception layer demo for AI agents",
    packages=find_packages(),
    install_requires=[
        "langchain>=0.2.10",
        "langchain-openai>=0.1.7",
        "openai>=1.30.0",
        "python-dotenv>=1.0.1",
        "requests>=2.32.0",
    ],
)
