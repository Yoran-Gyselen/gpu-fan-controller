#pragma once

namespace Protocol
{
    namespace Verb
    {
        inline constexpr char GET[] = "GET";
        inline constexpr char SET[] = "SET";

        inline constexpr char PING[] = "PING";
        inline constexpr char HEARTBEAT[] = "HEARTBEAT";
        inline constexpr char HELP[] = "HELP";
        
        inline constexpr char CLEAR[] = "CLEAR";
    }

    namespace Object
    {
        inline constexpr char PWM[] = "PWM";
        inline constexpr char RPM[] = "RPM";
        inline constexpr char STATUS[] = "STATUS";
        inline constexpr char VERSION[] = "VERSION";
        inline constexpr char INFO[] = "INFO";
        inline constexpr char FAULTS[] = "FAULTS";
    }
}