# QuestManager — Java OOP module

Учебная объектно-ориентированная реализация предметной области
системы управления бронированиями квестов.

## Requirements
- Java 21 or newer

## Compile
From the project root:

    javac -encoding UTF-8 -d java/out java/src/questmanager/*.java

## Run

    java -cp java/out questmanager.Main

## Main classes
- Quest — quest information.
- Customer — customer information.
- Employee — abstract employee class.
- Operator and SeniorOperator — employee specializations.
- Booking — booking lifecycle.
- Payment — payment information.
- PaymentProcessor — payment processing interface.
- CashPaymentProcessor, CardPaymentProcessor,
  OnlinePaymentProcessor — payment implementations.
- BookingService — business operations.
- Main — demonstration scenario.
